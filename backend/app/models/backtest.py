from datetime import date, datetime, timezone
from typing import Literal

from pydantic import BaseModel, model_validator
from sqlmodel import SQLModel, Field, Column
from sqlalchemy import JSON

from app.core.constants import BacktestStatus, OrderSide
from app.models.strategy import StrategyConfig


class BacktestRequest(BaseModel):
    strategy_id: int | None = None
    config: StrategyConfig | None = None
    start_date: date
    end_date: date

    @model_validator(mode="after")
    def exactly_one_source(self) -> "BacktestRequest":
        has_id = self.strategy_id is not None
        has_config = self.config is not None
        if has_id == has_config:
            raise ValueError(
                "Provide exactly one of strategy_id or config, not both or neither"
            )
        return self


class TradeRecord(BaseModel):
    entry_price: float
    exit_price: float
    entry_time: datetime
    exit_time: datetime
    quantity: float
    pnl: float
    pnl_pct: float
    side: OrderSide
    exit_reason: Literal["signal", "stop_loss", "take_profit"]


class BacktestResult(BaseModel):
    total_return: float
    annualized_return: float
    max_drawdown: float
    sharpe_ratio: float
    win_rate: float
    profit_factor: float
    total_trades: int
    trades: list[TradeRecord]
    equity_curve: list[dict]


class BacktestRun(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    strategy_id: int
    status: BacktestStatus = Field(default=BacktestStatus.PENDING)
    result: dict | None = Field(default=None, sa_column=Column(JSON))
    error_message: str | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
