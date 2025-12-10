"""Translation service abstraction."""
from __future__ import annotations

import logging

from langdetect import detect
from pydantic import BaseModel

try:
    from deep_translator import GoogleTranslator  # type: ignore
except ImportError:  # pragma: no cover - optional dependency
    GoogleTranslator = None

logger = logging.getLogger(__name__)


class TranslationRequest(BaseModel):
    text: str
    target_language: str
    source_language: str | None = None


class TranslatorService:
    def __init__(self, enabled: bool = True) -> None:
        self.enabled = enabled and GoogleTranslator is not None
        if not self.enabled:
            logger.warning("Translation disabled or dependency missing")

    async def translate(self, payload: TranslationRequest) -> str:
        if not self.enabled:
            return payload.text
        source = payload.source_language or detect(payload.text)
        if source.lower().startswith(payload.target_language.lower()):
            return payload.text
        translator = GoogleTranslator(source=source, target=payload.target_language)
        return translator.translate(payload.text)


translator = TranslatorService()
