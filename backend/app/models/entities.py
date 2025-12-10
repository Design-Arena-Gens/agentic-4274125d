"""SQLAlchemy ORM models representing the persistent store."""
from __future__ import annotations

import enum
from datetime import datetime
from typing import Any

from sqlalchemy import Boolean, Column, DateTime, Enum, ForeignKey, Integer, LargeBinary, String, Text
from sqlalchemy.dialects.sqlite import JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..core.database import Base


class Tenant(Base):
    __tablename__ = "tenants"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    display_name: Mapped[str] = mapped_column(String(120), nullable=False)
    locale: Mapped[str] = mapped_column(String(5), default="en")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    api_keys: Mapped[list[ApiKey]] = relationship("ApiKey", back_populates="tenant", cascade="all, delete-orphan")
    users: Mapped[list[TelegramAccount]] = relationship("TelegramAccount", back_populates="tenant", cascade="all, delete-orphan")
    rules: Mapped[list[ForwardRule]] = relationship("ForwardRule", back_populates="tenant", cascade="all, delete-orphan")
    groups: Mapped[list[TargetGroup]] = relationship("TargetGroup", back_populates="tenant", cascade="all, delete-orphan")


class ApiKey(Base):
    __tablename__ = "api_keys"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenants.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    hashed_key: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    tenant: Mapped[Tenant] = relationship("Tenant", back_populates="api_keys")


class TelegramSessionState(enum.Enum):
    pending = "pending"
    active = "active"
    error = "error"


class TelegramAccount(Base):
    __tablename__ = "telegram_accounts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenants.id", ondelete="CASCADE"))
    phone_number: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    session_blob: Mapped[bytes] = mapped_column(LargeBinary, nullable=True)
    session_state: Mapped[TelegramSessionState] = mapped_column(Enum(TelegramSessionState), default=TelegramSessionState.pending)
    display_name: Mapped[str] = mapped_column(String(120), nullable=True)
    last_connected_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    tenant: Mapped[Tenant] = relationship("Tenant", back_populates="users")
    logs: Mapped[list[MessageLog]] = relationship("MessageLog", back_populates="account")


class ForwardRule(Base):
    __tablename__ = "forward_rules"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenants.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    priority: Mapped[int] = mapped_column(Integer, default=100)
    match_keywords: Mapped[list[str] | None] = mapped_column(JSON, nullable=True)
    match_regex: Mapped[str | None] = mapped_column(String(255), nullable=True)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    target_group_id: Mapped[int | None] = mapped_column(ForeignKey("target_groups.id", ondelete="SET NULL"))
    translate: Mapped[bool] = mapped_column(Boolean, default=False)
    translation_locale: Mapped[str | None] = mapped_column(String(5), nullable=True)
    ai_policy: Mapped[str | None] = mapped_column(String(50), nullable=True)
    extras: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)

    tenant: Mapped[Tenant] = relationship("Tenant", back_populates="rules")
    target_group: Mapped["TargetGroup"] = relationship("TargetGroup", back_populates="rules")


class TargetGroup(Base):
    __tablename__ = "target_groups"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenants.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    telegram_chat_id: Mapped[str] = mapped_column(String(64), nullable=False)
    locale: Mapped[str] = mapped_column(String(5), default="en")

    tenant: Mapped[Tenant] = relationship("Tenant", back_populates="groups")
    rules: Mapped[list[ForwardRule]] = relationship("ForwardRule", back_populates="target_group")


class MessageLog(Base):
    __tablename__ = "message_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenants.id", ondelete="CASCADE"))
    account_id: Mapped[int] = mapped_column(ForeignKey("telegram_accounts.id", ondelete="CASCADE"))
    source_chat_id: Mapped[str] = mapped_column(String(64), nullable=False)
    source_message_id: Mapped[int] = mapped_column(Integer, nullable=False)
    forwarded_chat_ids: Mapped[list[str]] = mapped_column(JSON, default=list)
    payload_snapshot: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    processing_status: Mapped[str] = mapped_column(String(32), default="processed")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    account: Mapped[TelegramAccount] = relationship("TelegramAccount", back_populates="logs")


class PaymentTransaction(Base):
    __tablename__ = "payment_transactions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenants.id", ondelete="CASCADE"))
    user_reference: Mapped[str] = mapped_column(String(120), nullable=False)
    amount: Mapped[str] = mapped_column(String(50), nullable=False)
    tx_hash: Mapped[str] = mapped_column(String(120), unique=True)
    status: Mapped[str] = mapped_column(String(32), default="pending")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    extras: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)


class TenantLocale(Base):
    __tablename__ = "tenant_locales"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenants.id", ondelete="CASCADE"))
    language: Mapped[str] = mapped_column(String(5), nullable=False)
    strings: Mapped[dict[str, str]] = mapped_column(JSON, default=dict)
