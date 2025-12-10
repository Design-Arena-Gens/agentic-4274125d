"""Tenant management endpoints."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.security import generate_token, hash_password
from ..models.entities import ApiKey, Tenant
from ..schemas.base import ApiKeyCreate, ApiKeyRead, ApiKeyWithSecret, TenantCreate, TenantRead
from .deps import get_session

router = APIRouter(prefix="/tenants", tags=["tenants"])


@router.post("", response_model=TenantRead, status_code=status.HTTP_201_CREATED)
async def create_tenant(payload: TenantCreate, db: AsyncSession = Depends(get_session)) -> Tenant:
    statement = select(Tenant).where(Tenant.name == payload.name)
    existing = await db.execute(statement)
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Tenant exists")
    tenant = Tenant(**payload.dict())
    db.add(tenant)
    await db.commit()
    await db.refresh(tenant)
    return tenant


@router.get("", response_model=list[TenantRead])
async def list_tenants(db: AsyncSession = Depends(get_session)) -> list[Tenant]:
    result = await db.execute(select(Tenant))
    return list(result.scalars())


@router.post("/{tenant_id}/api-keys", response_model=ApiKeyWithSecret, status_code=status.HTTP_201_CREATED)
async def issue_api_key(tenant_id: int, payload: ApiKeyCreate, db: AsyncSession = Depends(get_session)) -> ApiKeyWithSecret:
    statement = select(Tenant).where(Tenant.id == tenant_id)
    tenant = (await db.execute(statement)).scalar_one_or_none()
    if not tenant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tenant not found")
    token = generate_token()
    api_key = ApiKey(tenant_id=tenant_id, name=payload.name, hashed_key=hash_password(token))
    db.add(api_key)
    await db.commit()
    await db.refresh(api_key)
    return ApiKeyWithSecret.from_orm(api_key).copy(update={"token": token})


@router.get("/{tenant_id}/api-keys", response_model=list[ApiKeyRead])
async def list_api_keys(tenant_id: int, db: AsyncSession = Depends(get_session)) -> list[ApiKey]:
    result = await db.execute(select(ApiKey).where(ApiKey.tenant_id == tenant_id))
    return list(result.scalars())
