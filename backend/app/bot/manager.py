"""High-level orchestration tying Telethon events to the message pipeline."""
from __future__ import annotations

import logging

from sqlalchemy.ext.asyncio import AsyncSession
from telethon import events

from ..core.database import async_session_factory
from ..models.entities import TelegramAccount
from ..services.pipeline import IncomingMessage, MessagePipeline
from .userbot import registry

logger = logging.getLogger(__name__)


async def ensure_userbot(account: TelegramAccount) -> None:
    async def handler(event: events.NewMessage.Event) -> None:
        async with async_session_factory() as session:
            pipeline = MessagePipeline(session)
            message = IncomingMessage(
                tenant_id=account.tenant_id,
                account_id=account.id,
                chat_id=str(event.chat_id),
                message_id=event.message.id,
                text=event.raw_text or "",
                raw_payload=event.message.to_dict(),
            )
            forwarded = await pipeline.handle(message)
            logger.debug("Forwarded message %s to %s", event.message.id, forwarded)

    await registry.upsert(account, handler)
