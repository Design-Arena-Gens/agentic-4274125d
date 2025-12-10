"""Message processing pipeline orchestrating the userbot workflow."""
from __future__ import annotations

import logging
import re
from dataclasses import dataclass
from typing import Iterable

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..ai.classifier import classifier
from ..models.entities import ForwardRule, MessageLog, TargetGroup, TelegramAccount
from ..services.translation import translator, TranslationRequest

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class IncomingMessage:
    tenant_id: int
    account_id: int
    chat_id: str
    message_id: int
    text: str
    raw_payload: dict


class MessagePipeline:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def handle(self, message: IncomingMessage) -> list[str]:
        logger.info("Processing message %s from %s", message.message_id, message.chat_id)
        rules = await self._fetch_rules(message.tenant_id)
        matched_groups: list[str] = []
        for rule in rules:
            if not rule.enabled:
                continue
            if not self._matches_rule(rule, message.text):
                continue
            logger.debug("Rule %s matched message %s", rule.id, message.message_id)
            processed_text = message.text
            if rule.ai_policy:
                result = await classifier.classify(message.text, labels=[rule.ai_policy])
                if result.label != rule.ai_policy:
                    logger.info("AI policy %s rejected message %s", rule.ai_policy, message.message_id)
                    continue
            if rule.translate and rule.translation_locale:
                processed_text = await translator.translate(
                    TranslationRequest(text=processed_text, target_language=rule.translation_locale)
                )
            chat_ids = await self._resolve_target(rule)
            matched_groups.extend(chat_ids or [])
            await self._log_forward(message, chat_ids, processed_text)
        return matched_groups

    async def _fetch_rules(self, tenant_id: int) -> list[ForwardRule]:
        statement = (
            select(ForwardRule)
            .where(ForwardRule.tenant_id == tenant_id)
            .order_by(ForwardRule.priority.asc())
        )
        result = await self.db.execute(statement)
        return list(result.scalars())

    def _matches_rule(self, rule: ForwardRule, text: str) -> bool:
        lowered = text.lower()
        if rule.match_keywords:
            if not any(keyword.lower() in lowered for keyword in rule.match_keywords):
                return False
        if rule.match_regex:
            if not re.search(rule.match_regex, text, flags=re.IGNORECASE):
                return False
        return True

    async def _resolve_target(self, rule: ForwardRule) -> Iterable[str]:
        if rule.target_group_id is None:
            return []
        statement = select(TargetGroup.telegram_chat_id).where(TargetGroup.id == rule.target_group_id)
        result = await self.db.execute(statement)
        chat_id = result.scalar_one_or_none()
        return [chat_id] if chat_id else []

    async def _log_forward(self, message: IncomingMessage, chat_ids: Iterable[str], processed_text: str) -> None:
        log_entry = MessageLog(
            tenant_id=message.tenant_id,
            account_id=message.account_id,
            source_chat_id=message.chat_id,
            source_message_id=message.message_id,
            forwarded_chat_ids=list(chat_ids),
            payload_snapshot={"text": processed_text},
            processing_status="processed",
        )
        self.db.add(log_entry)
        await self.db.commit()


async def load_account(session: AsyncSession, account_id: int) -> TelegramAccount | None:
    statement = select(TelegramAccount).where(TelegramAccount.id == account_id)
    result = await session.execute(statement)
    return result.scalar_one_or_none()
