"""Target group management endpoints."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.entities import TargetGroup
from ..schemas.base import TargetGroupCreate, TargetGroupRead
from .deps import get_session, get_tenant

router = APIRouter(prefix="/groups", tags=["groups"])


@router.post("", response_model=TargetGroupRead, status_code=status.HTTP_201_CREATED)
async def create_group(
    payload: TargetGroupCreate,
    db: AsyncSession = Depends(get_session),
    tenant=Depends(get_tenant),
) -> TargetGroup:
    group = TargetGroup(tenant_id=tenant.id, **payload.dict())
    db.add(group)
    await db.commit()
    await db.refresh(group)
    return group


@router.get("", response_model=list[TargetGroupRead])
async def list_groups(
    db: AsyncSession = Depends(get_session),
    tenant=Depends(get_tenant),
) -> list[TargetGroup]:
    result = await db.execute(select(TargetGroup).where(TargetGroup.tenant_id == tenant.id))
    return list(result.scalars())


@router.delete("/{group_id}", status_code=status.HTTP_200_OK)
async def delete_group(
    group_id: int,
    db: AsyncSession = Depends(get_session),
    tenant=Depends(get_tenant),
) -> dict[str, str]:
    statement = select(TargetGroup).where(TargetGroup.id == group_id, TargetGroup.tenant_id == tenant.id)
    group = (await db.execute(statement)).scalar_one_or_none()
    if not group:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Group not found")
    await db.delete(group)
    await db.commit()
    return {"status": "deleted"}
