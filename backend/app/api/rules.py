"""Forwarding rule CRUD."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.entities import ForwardRule
from ..schemas.base import ForwardRuleCreate, ForwardRuleRead
from .deps import get_session, get_tenant

router = APIRouter(prefix="/rules", tags=["rules"])


@router.post("", response_model=ForwardRuleRead, status_code=status.HTTP_201_CREATED)
async def create_rule(
    payload: ForwardRuleCreate,
    db: AsyncSession = Depends(get_session),
    tenant=Depends(get_tenant),
) -> ForwardRule:
    rule = ForwardRule(tenant_id=tenant.id, **payload.dict())
    db.add(rule)
    await db.commit()
    await db.refresh(rule)
    return rule


@router.get("", response_model=list[ForwardRuleRead])
async def list_rules(
    db: AsyncSession = Depends(get_session),
    tenant=Depends(get_tenant),
) -> list[ForwardRule]:
    result = await db.execute(select(ForwardRule).where(ForwardRule.tenant_id == tenant.id))
    return list(result.scalars())


@router.put("/{rule_id}", response_model=ForwardRuleRead)
async def update_rule(
    rule_id: int,
    payload: ForwardRuleCreate,
    db: AsyncSession = Depends(get_session),
    tenant=Depends(get_tenant),
) -> ForwardRule:
    statement = select(ForwardRule).where(ForwardRule.id == rule_id, ForwardRule.tenant_id == tenant.id)
    rule = (await db.execute(statement)).scalar_one_or_none()
    if not rule:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Rule not found")
    for key, value in payload.dict().items():
        setattr(rule, key, value)
    await db.commit()
    await db.refresh(rule)
    return rule


@router.delete("/{rule_id}", status_code=status.HTTP_200_OK)
async def delete_rule(
    rule_id: int,
    db: AsyncSession = Depends(get_session),
    tenant=Depends(get_tenant),
) -> dict[str, str]:
    statement = select(ForwardRule).where(ForwardRule.id == rule_id, ForwardRule.tenant_id == tenant.id)
    rule = (await db.execute(statement)).scalar_one_or_none()
    if not rule:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Rule not found")
    await db.delete(rule)
    await db.commit()
    return {"status": "deleted"}
