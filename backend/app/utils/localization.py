"""Localization utilities."""
from __future__ import annotations

import json
from pathlib import Path

from ..core.config import settings


def load_locale(language: str) -> dict[str, str]:
    fallback = settings.default_locale
    locales_dir = Path(__file__).resolve().parents[1] / "locales"
    path = locales_dir / f"{language}.json"
    if not path.exists():
        path = locales_dir / f"{fallback}.json"
    return json.loads(path.read_text("utf-8"))
