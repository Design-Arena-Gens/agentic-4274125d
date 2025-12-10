"""Common dependencies for API routes."""
from __future__ import annotations

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.database import get_db
from ..core.security import verify_password
from ..models.entities import ApiKey, Tenant


async def get_tenant(
    api_key: str = Header(..., alias="X-API-Key"),
    db: AsyncSession = Depends(get_db),
) -> Tenant:
    statement = select(ApiKey, Tenant).join(ApiKey.tenant)
    result = await db.execute(statement)
    for api_key_obj, tenant in result.all():
        if verify_password(api_key, api_key_obj.hashed_key):
            return tenant
    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API key")


async def get_session(db: AsyncSession = Depends(get_db)) -> AsyncSession:
    return db
