from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db_session
from app.models.backtest import BacktestRun

router = APIRouter(prefix="/api/backtest", tags=["backtest"])


@router.get("/{backtest_id}")
async def get_backtest_by_id(
    backtest_id: int,
    session: AsyncSession = Depends(get_db_session),
) -> BacktestRun:
    run = await session.get(BacktestRun, backtest_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Backtest run not found")
    return run
