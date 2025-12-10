"""Telegram account onboarding endpoints."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.security import decrypt_string, encrypt_string
from ..models.entities import TelegramAccount, TelegramSessionState
from ..schemas.base import TelegramAccountCreate, TelegramAccountRead
from .deps import get_session, get_tenant

router = APIRouter(prefix="/accounts", tags=["accounts"])


@router.post("", response_model=TelegramAccountRead, status_code=status.HTTP_201_CREATED)
async def create_account(
    payload: TelegramAccountCreate,
    db: AsyncSession = Depends(get_session),
    tenant=Depends(get_tenant),
) -> TelegramAccount:
    statement = select(TelegramAccount).where(TelegramAccount.phone_number == payload.phone_number)
    existing = await db.execute(statement)
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Account exists")
    account = TelegramAccount(
        tenant_id=tenant.id,
        phone_number=payload.phone_number,
        display_name=payload.display_name,
        session_state=TelegramSessionState.pending,
    )
    db.add(account)
    await db.commit()
    await db.refresh(account)
    return account


@router.put("/{account_id}/session", response_model=TelegramAccountRead)
async def upload_session_blob(
    account_id: int,
    session_string: str,
    db: AsyncSession = Depends(get_session),
    tenant=Depends(get_tenant),
) -> TelegramAccount:
    account = await _get_account(db, account_id, tenant.id)
    account.session_blob = encrypt_string(session_string)
    account.session_state = TelegramSessionState.active
    await db.commit()
    await db.refresh(account)
    return account


@router.get("/{account_id}", response_model=TelegramAccountRead)
async def get_account(
    account_id: int,
    db: AsyncSession = Depends(get_session),
    tenant=Depends(get_tenant),
) -> TelegramAccount:
    return await _get_account(db, account_id, tenant.id)


async def _get_account(db: AsyncSession, account_id: int, tenant_id: int) -> TelegramAccount:
    statement = select(TelegramAccount).where(
        TelegramAccount.id == account_id, TelegramAccount.tenant_id == tenant_id
    )
    account = (await db.execute(statement)).scalar_one_or_none()
    if not account:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")
    return account
