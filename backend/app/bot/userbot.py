"""Telegram userbot manager using Telethon."""
from __future__ import annotations

import asyncio
import logging
from pathlib import Path
from typing import Awaitable, Callable

from telethon import TelegramClient, events

from ..core.config import settings
from ..core.security import decrypt_blob, encrypt_blob
from ..models.entities import TelegramAccount

logger = logging.getLogger(__name__)

IncomingHandler = Callable[[events.NewMessage.Event], Awaitable[None]]


class UserbotSession:
    def __init__(self, account: TelegramAccount, handler: IncomingHandler) -> None:
        self.account = account
        self.handler = handler
        self.client: TelegramClient | None = None

    async def start(self) -> None:
        session_path = _session_file(self.account.phone_number)
        session_data = None
        if self.account.session_blob:
            session_data = decrypt_blob(self.account.session_blob)
        client = TelegramClient(
            session=session_path if session_data is None else bytes(session_data),
            api_id=settings.telegram_api_id,
            api_hash=settings.telegram_api_hash,
        )
        self.client = client
        client.add_event_handler(self.handler, events.NewMessage(incoming=True))
        await client.start(phone=self.account.phone_number)
        logger.info("Userbot started for %s", self.account.phone_number)

    async def stop(self) -> None:
        if self.client:
            await self.client.disconnect()
            logger.info("Userbot stopped for %s", self.account.phone_number)

    async def save_session(self) -> None:
        if self.client:
            session_bytes = self.client.session.save()
            self.account.session_blob = encrypt_blob(session_bytes)


class UserbotRegistry:
    def __init__(self) -> None:
        self._registry: dict[int, UserbotSession] = {}
        self._lock = asyncio.Lock()

    async def upsert(self, account: TelegramAccount, handler: IncomingHandler) -> UserbotSession:
        async with self._lock:
            existing = self._registry.get(account.id)
            if existing:
                return existing
            session = UserbotSession(account=account, handler=handler)
            self._registry[account.id] = session
            asyncio.create_task(session.start())
            return session

    async def stop(self, account_id: int) -> None:
        async with self._lock:
            session = self._registry.pop(account_id, None)
        if session:
            await session.stop()


registry = UserbotRegistry()


def _session_file(phone: str) -> Path:
    sanitized = phone.replace("+", "")
    return settings.session_dir / f"session_{sanitized}.session"
