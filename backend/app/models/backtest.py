import json
from datetime import date, datetime, timezone
from typing import Literal

from pydantic import BaseModel, model_validator
from sqlmodel import SQLModel, Field as SQLField

from app.models.strategy import StrategyConfigDTO


class BacktestRequest(BaseModel):
    strategy_id: int | None = None
    config: StrategyConfigDTO | None = None
    start_date: date
    end_date: date
    data_source: Literal["binance", "yfinance"] = "binance"
    interval: str = "1d"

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


class BacktestRunTable(SQLModel, table=True):
    __tablename__ = "backtest_runs"

    id: int | None = SQLField(default=None, primary_key=True)
    strategy_id: int
    status: str = "pending"
    result_json: str | None = None
    error_message: str | None = None
    config_json: str = "{}"
    created_at: datetime = SQLField(default_factory=lambda: datetime.now(timezone.utc))

    def to_backtest_run_out(self) -> "BacktestRunOut":
        result = json.loads(self.result_json) if self.result_json else None
        return BacktestRunOut(
            id=self.id,  # type: ignore[arg-type]
            strategy_id=self.strategy_id,
            status=self.status,
            result=result,
            error_message=self.error_message,
            created_at=self.created_at.isoformat(),
        )


class BacktestRunOut(BaseModel):
    id: int
    strategy_id: int
    status: str
    result: dict | None
    error_message: str | None
    created_at: str
