"""Payment webhooks and verification endpoints."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.entities import PaymentTransaction
from ..schemas.base import PaymentTransactionRead
from ..services.payments import get_gateway
from .deps import get_session, get_tenant

router = APIRouter(prefix="/payments", tags=["payments"])


gateway = get_gateway()


@router.post("/verify/{tx_hash}", response_model=PaymentTransactionRead)
async def verify_transaction(
    tx_hash: str,
    db: AsyncSession = Depends(get_session),
    tenant=Depends(get_tenant),
) -> PaymentTransaction:
    statement = select(PaymentTransaction).where(
        PaymentTransaction.tx_hash == tx_hash,
        PaymentTransaction.tenant_id == tenant.id,
    )
    tx = (await db.execute(statement)).scalar_one_or_none()
    if not tx:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transaction not found")
    if await gateway.verify_transaction(tx_hash):
        tx.status = "confirmed"
    else:
        raise HTTPException(status_code=status.HTTP_424_FAILED_DEPENDENCY, detail="Transaction pending")
    await db.commit()
    await db.refresh(tx)
    return tx
