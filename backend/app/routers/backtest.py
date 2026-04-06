from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_async_session
from app.models.backtest import BacktestRequest, BacktestRunOut, BacktestRunTable
from app.services.backtest_runner import run_backtest_stream

router = APIRouter(prefix="/api/backtest", tags=["backtest"])


@router.post("/run")
async def run_backtest(
    request: BacktestRequest,
    db: AsyncSession = Depends(get_async_session),
) -> StreamingResponse:
    return StreamingResponse(
        run_backtest_stream(request, db),
        media_type="text/event-stream",
    )


@router.get("/{run_id}")
async def get_backtest_run(
    run_id: int,
    db: AsyncSession = Depends(get_async_session),
) -> BacktestRunOut:
    row = await db.get(BacktestRunTable, run_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Backtest run not found")
    return row.to_backtest_run_out()


@router.get("/strategy/{strategy_id}/latest")
async def get_latest_backtest(
    strategy_id: int,
    db: AsyncSession = Depends(get_async_session),
) -> BacktestRunOut | None:
    result = await db.execute(
        select(BacktestRunTable)
        .where(BacktestRunTable.strategy_id == strategy_id)
        .order_by(BacktestRunTable.created_at.desc())
        .limit(1)
    )
    row = result.scalar_one_or_none()
    if row is None:
        return None
    return row.to_backtest_run_out()
