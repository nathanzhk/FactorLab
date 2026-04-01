from datetime import date, datetime, timezone

import pytest
from pydantic import ValidationError

from app.models.strategy import StrategyConfig, StrategyCondition
from app.models.backtest import (
    BacktestRequest,
    TradeRecord,
    BacktestResult,
    BacktestRun,
)
from app.core.constants import BacktestStatus, OrderSide


class TestBacktestRequest:
    def test_valid_with_strategy_id(self):
        req = BacktestRequest(
            strategy_id=1,
            start_date=date(2024, 1, 1),
            end_date=date(2024, 12, 31),
        )
        assert req.strategy_id == 1
        assert req.config is None

    def test_valid_with_inline_config(self):
        config = StrategyConfig(
            symbol="BTCUSDT",
            timeframe="1h",
            entry_conditions=[
                StrategyCondition(indicator="RSI", operator="<", value=30.0)
            ],
            exit_conditions=[
                StrategyCondition(indicator="RSI", operator=">", value=70.0)
            ],
            take_profit=0.05,
            stop_loss=0.02,
            position_size=0.1,
        )
        req = BacktestRequest(
            config=config,
            start_date=date(2024, 1, 1),
            end_date=date(2024, 12, 31),
        )
        assert req.config is not None
        assert req.strategy_id is None

    def test_both_strategy_id_and_config_rejected(self):
        config = StrategyConfig(
            symbol="BTCUSDT",
            timeframe="1h",
            entry_conditions=[
                StrategyCondition(indicator="RSI", operator="<", value=30.0)
            ],
            exit_conditions=[
                StrategyCondition(indicator="RSI", operator=">", value=70.0)
            ],
            take_profit=0.05,
            stop_loss=0.02,
            position_size=0.1,
        )
        with pytest.raises(ValidationError):
            BacktestRequest(
                strategy_id=1,
                config=config,
                start_date=date(2024, 1, 1),
                end_date=date(2024, 12, 31),
            )

    def test_neither_strategy_id_nor_config_rejected(self):
        with pytest.raises(ValidationError):
            BacktestRequest(
                start_date=date(2024, 1, 1),
                end_date=date(2024, 12, 31),
            )


class TestTradeRecord:
    def test_valid_trade(self):
        trade = TradeRecord(
            entry_price=50000.0,
            exit_price=52000.0,
            entry_time=datetime(2024, 6, 1, tzinfo=timezone.utc),
            exit_time=datetime(2024, 6, 2, tzinfo=timezone.utc),
            pnl=2000.0,
            side=OrderSide.BUY,
        )
        assert trade.pnl == 2000.0
        assert trade.side == OrderSide.BUY


class TestBacktestResult:
    def test_valid_result(self):
        result = BacktestResult(
            total_return=0.15,
            annualized_return=0.30,
            max_drawdown=0.08,
            sharpe_ratio=1.5,
            win_rate=0.6,
            profit_factor=2.0,
            trades=[],
        )
        assert result.total_return == 0.15
        assert result.trades == []


class TestBacktestRun:
    def test_defaults(self):
        run = BacktestRun(strategy_id=1)
        assert run.status == BacktestStatus.PENDING
        assert run.result is None
        assert run.error_message is None
