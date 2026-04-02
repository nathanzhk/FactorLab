import pytest
from pydantic import ValidationError

from app.models.strategy import (
    Strategy,
    StrategyConfig,
    StrategyRequest,
)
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


class TestStrategyRequest:
    def test_valid_request_defaults(self):
        req = StrategyRequest(text="Buy BTC when RSI < 30")
        assert req.text == "Buy BTC when RSI < 30"
        assert req.language == "en"

    def test_valid_request_chinese(self):
        req = StrategyRequest(text="当RSI低于30时买入BTC", language="zh")
        assert req.language == "zh"

    def test_invalid_language_rejected(self):
        with pytest.raises(ValidationError):
            StrategyRequest(text="hello", language="fr")

    def test_empty_text_rejected(self):
        with pytest.raises(ValidationError):
            StrategyRequest(text="")


class TestStrategyConfig:
    def test_valid_config(self):
        config = StrategyConfig(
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
        assert config.symbol == "BTCUSDT"
        assert config.initial_capital == 10000.0
        assert config.buy_size_pct == 0.1
        assert config.sell_size_pct == 0.5

    def test_invalid_buy_size_pct_rejected(self):
        with pytest.raises(ValidationError):
            StrategyConfig(
                symbol="BTCUSDT",
                timeframe="1h",
                initial_capital=10000.0,
                buy_tree=_make_simple_tree(),
                buy_size_pct=1.5,
                sell_tree=_make_simple_tree(),
                sell_size_pct=0.5,
                stop_loss_pct=0.05,
                take_profit_pct=0.10,
            )

    def test_zero_initial_capital_rejected(self):
        with pytest.raises(ValidationError):
            StrategyConfig(
                symbol="BTCUSDT",
                timeframe="1h",
                initial_capital=0,
                buy_tree=_make_simple_tree(),
                buy_size_pct=0.1,
                sell_tree=_make_simple_tree(),
                sell_size_pct=0.5,
                stop_loss_pct=0.05,
                take_profit_pct=0.10,
            )


class TestStrategy:
    def test_strategy_table_fields(self):
        strategy = Strategy(
            user_text="Buy when RSI < 30",
            parsed_config={"symbol": "BTCUSDT"},
        )
        assert strategy.user_text == "Buy when RSI < 30"
        assert strategy.parsed_config == {"symbol": "BTCUSDT"}
        assert strategy.id is None  # Not persisted yet
