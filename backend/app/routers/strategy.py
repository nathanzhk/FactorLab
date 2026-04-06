from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from app.dependencies import get_db_session
from app.models.strategy import Strategy

router = APIRouter(prefix="/api/strategy", tags=["strategy"])


@router.get("/history")
async def get_strategy_history(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    session: AsyncSession = Depends(get_db_session),
) -> list[Strategy]:
    statement = select(Strategy).offset(offset).limit(limit)
    result = await session.execute(statement)
    return list(result.scalars().all())


@router.get("/{strategy_id}")
async def get_strategy_by_id(
    strategy_id: int,
    session: AsyncSession = Depends(get_db_session),
) -> Strategy:
    strategy = await session.get(Strategy, strategy_id)
    if strategy is None:
        raise HTTPException(status_code=404, detail="Strategy not found")
    return strategy
