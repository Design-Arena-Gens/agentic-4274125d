"""Core configuration handling for the FastAPI backend."""
from __future__ import annotations

import logging
import os
from functools import lru_cache
from pathlib import Path
from typing import Any

from pydantic import AnyHttpUrl, Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


logger = logging.getLogger(__name__)


class Settings(BaseSettings):
    """Application settings derived from environment variables."""

    app_name: str = Field(default="Telegram Relay Hub")
    api_prefix: str = Field(default="/api")
    secret_key: str = Field(default="change-me")
    access_token_expire_minutes: int = Field(default=60 * 24)
    # Database configuration
    sqlite_path: str = Field(default="./storage/app.db")
    database_url: str | None = Field(default=None)
    alembic_migration_path: str = Field(default="backend/app/migrations")

    # Localization
    default_locale: str = Field(default="en")
    supported_locales: list[str] = Field(default_factory=lambda: ["en", "de"])

    # Telegram configuration
    telegram_api_id: int | None = Field(default=None)
    telegram_api_hash: str | None = Field(default=None)
    telegram_bot_token: str | None = Field(default=None)

    # Crypto payments
    tron_api_key: str | None = Field(default=None)
    binance_smart_chain_rpc: AnyHttpUrl | None = Field(default=None)
    usdt_contract_address: str = Field(
        default="0x55d398326f99059fF775485246999027B3197955",  # USDT BEP-20 mainnet
    )

    # Feature flags
    enable_background_workers: bool = Field(default=True)
    enable_translation: bool = Field(default=True)
    enable_ai_classification: bool = Field(default=True)

    # Paths
    base_dir: Path = Field(default=Path(__file__).resolve().parents[2])
    session_dir: Path = Field(default=Path("./storage/sessions"))
    log_dir: Path = Field(default=Path("./storage/logs"))

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    @field_validator("session_dir", "log_dir", mode="before")
    def _ensure_path(cls, value: Any) -> Path:  # noqa: D401
        if isinstance(value, Path):
            path = value
        else:
            path = Path(str(value))
        path.mkdir(parents=True, exist_ok=True)
        return path

    @property
    def effective_database_url(self) -> str:
        if self.database_url:
            return self.database_url
        sqlite_path = Path(self.sqlite_path)
        if not sqlite_path.is_absolute():
            sqlite_path = self.base_dir / sqlite_path
        sqlite_path.parent.mkdir(parents=True, exist_ok=True)
        return f"sqlite+aiosqlite:///{sqlite_path}"


@lru_cache()
def get_settings() -> Settings:
    settings = Settings()
    logger.debug("Loaded settings: %s", settings.model_dump())
    return settings


settings = get_settings()
