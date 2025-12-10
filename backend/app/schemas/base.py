"""Pydantic schemas shared across API endpoints."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field, ConfigDict


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class TenantCreate(BaseModel):
    name: str = Field(min_length=3, max_length=100)
    display_name: str = Field(min_length=3, max_length=120)
    locale: str = Field(default="en")


class TenantRead(ORMModel):
    id: int
    name: str
    display_name: str
    locale: str
    created_at: datetime


class ApiKeyCreate(BaseModel):
    name: str


class ApiKeyRead(ORMModel):
    id: int
    name: str
    created_at: datetime


class ApiKeyWithSecret(ApiKeyRead):
    token: str


class TelegramAccountCreate(BaseModel):
    phone_number: str
    display_name: str | None = None


class TelegramAccountRead(ORMModel):
    id: int
    tenant_id: int
    phone_number: str
    session_state: str
    display_name: str | None
    last_connected_at: datetime | None


class TargetGroupCreate(BaseModel):
    name: str
    telegram_chat_id: str
    locale: str = "en"


class TargetGroupRead(ORMModel):
    id: int
    name: str
    telegram_chat_id: str
    locale: str


class ForwardRuleCreate(BaseModel):
    name: str
    priority: int = 100
    match_keywords: list[str] | None = None
    match_regex: str | None = None
    enabled: bool = True
    target_group_id: int
    translate: bool = False
    translation_locale: str | None = None
    ai_policy: str | None = None


class ForwardRuleRead(ORMModel):
    id: int
    tenant_id: int
    name: str
    priority: int
    match_keywords: list[str] | None
    match_regex: str | None
    enabled: bool
    target_group_id: int | None
    translate: bool
    translation_locale: str | None
    ai_policy: str | None


class MessageLogRead(ORMModel):
    id: int
    tenant_id: int
    account_id: int
    source_chat_id: str
    source_message_id: int
    forwarded_chat_ids: list[str]
    payload_snapshot: dict[str, Any] | None
    processing_status: str
    created_at: datetime


class PaymentTransactionRead(ORMModel):
    id: int
    tenant_id: int
    user_reference: str
    amount: str
    tx_hash: str
    status: str
    created_at: datetime
    extras: dict[str, Any] | None


class TokenResponse(BaseModel):
    token: str
    expires_in: int
