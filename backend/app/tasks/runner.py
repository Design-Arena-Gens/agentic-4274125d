"""Background worker to ensure Telethon sessions are running."""
from __future__ import annotations

import asyncio
import logging

from sqlalchemy import select

from ..core.config import settings
from ..core.database import async_session_factory
from ..models.entities import TelegramAccount, TelegramSessionState
from ..bot.manager import ensure_userbot

logger = logging.getLogger(__name__)


async def worker(interval: float = 30.0) -> None:
    if not settings.enable_background_workers:
        logger.info("Background workers disabled")
        return
    while True:
        async with async_session_factory() as session:
            statement = select(TelegramAccount).where(
                TelegramAccount.session_state == TelegramSessionState.active
            )
            result = await session.execute(statement)
            accounts = list(result.scalars())
        for account in accounts:
            try:
                await ensure_userbot(account)
            except Exception as exc:  # noqa: BLE001
                logger.exception("Failed to bootstrap userbot for %s: %s", account.phone_number, exc)
        await asyncio.sleep(interval)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(worker())
