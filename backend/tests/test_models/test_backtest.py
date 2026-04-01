from datetime import date, datetime, timezone

import pytest
from pydantic import ValidationError

from app.models.strategy import StrategyConfig
from app.models.backtest import (
    BacktestRequest,
    TradeRecord,
    BacktestResult,
    BacktestRun,
)
from app.core.constants import BacktestStatus, OrderSide
from services.decision_tree.tree import DecisionTree
from services.indicators.relative_strength import RelativeStrengthIndicator


def _make_simple_tree() -> DecisionTree:
    rsi = RelativeStrengthIndicator(period=14)
    return DecisionTree(
        root={
            "operator": "<",
            "indicator": rsi,
            "output": "rsi_14",
            "threshold": 30.0,
        }
    )


def _make_config() -> StrategyConfig:
    return StrategyConfig(
        symbol="BTCUSDT",
        timeframe="1h",
        initial_capital=10000.0,
        buy_tree=_make_simple_tree(),
        buy_size_pct=0.1,
        sell_tree=_make_simple_tree(),
        sell_size_pct=0.5,
        stop_loss_pct=0.05,
        take_profit_pct=0.10,
    )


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
        req = BacktestRequest(
            config=_make_config(),
            start_date=date(2024, 1, 1),
            end_date=date(2024, 12, 31),
        )
        assert req.config is not None
        assert req.strategy_id is None

    def test_both_strategy_id_and_config_rejected(self):
        with pytest.raises(ValidationError):
            BacktestRequest(
                strategy_id=1,
                config=_make_config(),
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
            quantity=0.1,
            pnl=200.0,
            pnl_pct=0.04,
            side=OrderSide.BUY,
            exit_reason="signal",
        )
        assert trade.pnl == 200.0
        assert trade.side == OrderSide.BUY
        assert trade.quantity == 0.1
        assert trade.exit_reason == "signal"


class TestBacktestResult:
    def test_valid_result(self):
        result = BacktestResult(
            total_return=0.15,
            annualized_return=0.30,
            max_drawdown=0.08,
            sharpe_ratio=1.5,
            win_rate=0.6,
            profit_factor=2.0,
            total_trades=0,
            trades=[],
            equity_curve=[],
        )
        assert result.total_return == 0.15
        assert result.trades == []
        assert result.total_trades == 0


class TestBacktestRun:
    def test_defaults(self):
        run = BacktestRun(strategy_id=1)
        assert run.status == BacktestStatus.PENDING
        assert run.result is None
        assert run.error_message is None
