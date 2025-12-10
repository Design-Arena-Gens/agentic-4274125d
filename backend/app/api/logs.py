"""Endpoints for message log retrieval."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.entities import MessageLog
from ..schemas.base import MessageLogRead
from .deps import get_session, get_tenant

router = APIRouter(prefix="/logs", tags=["logs"])


@router.get("", response_model=list[MessageLogRead])
async def list_logs(
    limit: int = 50,
    db: AsyncSession = Depends(get_session),
    tenant=Depends(get_tenant),
) -> list[MessageLog]:
    statement = (
        select(MessageLog)
        .where(MessageLog.tenant_id == tenant.id)
        .order_by(MessageLog.created_at.desc())
        .limit(limit)
    )
    result = await db.execute(statement)
    return list(result.scalars())
