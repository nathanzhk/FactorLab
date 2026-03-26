from datetime import datetime, timezone
from typing import Literal

import pytest
from pydantic import ValidationError

from app.models.strategy import (
    StrategyRequest,
    StrategyCondition,
    StrategyConfig,
    Strategy,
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


class TestStrategyCondition:
    def test_valid_condition(self):
        cond = StrategyCondition(indicator="RSI", operator="<", value=30.0)
        assert cond.indicator == "RSI"
        assert cond.operator == "<"
        assert cond.value == 30.0

    def test_invalid_operator_rejected(self):
        with pytest.raises(ValidationError):
            StrategyCondition(indicator="RSI", operator="LIKE", value=30.0)


class TestStrategyConfig:
    def test_valid_config(self):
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
        assert config.symbol == "BTCUSDT"
        assert len(config.entry_conditions) == 1

    def test_missing_entry_conditions_rejected(self):
        with pytest.raises(ValidationError):
            StrategyConfig(
                symbol="BTCUSDT",
                timeframe="1h",
                entry_conditions=[],
                exit_conditions=[
                    StrategyCondition(indicator="RSI", operator=">", value=70.0)
                ],
                take_profit=0.05,
                stop_loss=0.02,
                position_size=0.1,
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
