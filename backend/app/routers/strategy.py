import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_async_session
from app.models.strategy import StrategyOut, StrategyTable

router = APIRouter(prefix="/api/strategy", tags=["strategy"])


@router.get("/history")
async def get_history(
    limit: int = 20,
    offset: int = 0,
    session: AsyncSession = Depends(get_async_session),
) -> list[StrategyOut]:
    result = await session.execute(
        select(StrategyTable)
        .order_by(StrategyTable.created_at.desc())
        .offset(offset)
        .limit(limit)
    )
    rows = result.scalars().all()
    return [row.to_strategy_out() for row in rows]


@router.get("/{strategy_id}")
async def get_strategy(
    strategy_id: int,
    session: AsyncSession = Depends(get_async_session),
) -> StrategyOut:
    row = await session.get(StrategyTable, strategy_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Strategy not found")
    return row.to_strategy_out()
