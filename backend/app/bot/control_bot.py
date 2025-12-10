"""Administrative Telegram bot powered by aiogram."""
from __future__ import annotations

import asyncio
import logging

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message
from sqlalchemy import select

from ..core.config import settings
from ..core.database import async_session_factory
from ..models.entities import MessageLog, Tenant

logger = logging.getLogger(__name__)


async def start_bot() -> None:
    if not settings.telegram_bot_token:
        logger.warning("telegram_bot_token not configured; skipping control bot startup")
        return
    bot = Bot(token=settings.telegram_bot_token)
    dispatcher = Dispatcher()

    @dispatcher.message(Command("start"))
    async def handle_start(message: Message) -> None:
        await message.answer(
            "Welcome to Telegram Relay Hub control bot. Use /status <tenant> to view forwarding stats."
        )

    @dispatcher.message(Command("status"), F.text)
    async def handle_status(message: Message) -> None:
        args = message.text.split(maxsplit=1)
        if len(args) < 2:
            await message.answer("Please provide tenant slug: /status <slug>")
            return
        tenant_slug = args[1].strip()
        async with async_session_factory() as session:
            tenant = (
                await session.execute(select(Tenant).where(Tenant.name == tenant_slug))
            ).scalar_one_or_none()
            if not tenant:
                await message.answer(f"Tenant {tenant_slug} not found")
                return
            logs_query = (
                await session.execute(
                    select(MessageLog).where(MessageLog.tenant_id == tenant.id).limit(5)
                )
            )
            logs = list(logs_query.scalars())
        if not logs:
            await message.answer("No logs yet for this tenant")
            return
        lines = ["Recent forwards:"]
        for log in logs:
            lines.append(
                f"#{log.id}: chat {log.source_chat_id} -> {', '.join(log.forwarded_chat_ids)}"
            )
        await message.answer("\n".join(lines))

    await dispatcher.start_polling(bot)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(start_bot())
