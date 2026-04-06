import json
from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlmodel import SQLModel, Field as SQLField

from app.core.constants import DEFAULT_COMMISSION_RATE, DEFAULT_SLIPPAGE_RATE
from services.decision_tree.tree import DecisionTree


class StrategyRequest(BaseModel):
    text: str
    language: Literal["en", "zh"] = "en"

    @field_validator("text")
    @classmethod
    def text_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("text must not be empty")
        return v


class StrategyConfig(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    symbol: str
    timeframe: str
    initial_capital: float = Field(gt=0)
    buy_tree: DecisionTree
    buy_size_pct: float = Field(gt=0, le=1)
    sell_tree: DecisionTree
    sell_size_pct: float = Field(gt=0, le=1)
    stop_loss_pct: float = Field(ge=0, le=1)
    take_profit_pct: float = Field(ge=0, le=1)
    commission_rate: float = Field(default=DEFAULT_COMMISSION_RATE, ge=0)
    slippage_rate: float = Field(default=DEFAULT_SLIPPAGE_RATE, ge=0)


class StrategyConfigDTO(BaseModel):
    """JSON-safe version of StrategyConfig with dict trees instead of DecisionTree objects."""

    symbol: str = "BTCUSDT"
    timeframe: str = "1d"
    initial_capital: float = Field(default=10000, gt=0)
    buy_tree: dict = Field(default_factory=dict)
    buy_size_pct: float = Field(default=1.0, gt=0, le=1)
    sell_tree: dict = Field(default_factory=dict)
    sell_size_pct: float = Field(default=1.0, gt=0, le=1)
    stop_loss_pct: float = Field(default=0.0, ge=0, le=1)
    take_profit_pct: float = Field(default=0.0, ge=0, le=1)
    commission_rate: float = Field(default=DEFAULT_COMMISSION_RATE, ge=0)
    slippage_rate: float = Field(default=DEFAULT_SLIPPAGE_RATE, ge=0)


class StrategyTable(SQLModel, table=True):
    __tablename__ = "strategies"

    id: int | None = SQLField(default=None, primary_key=True)
    user_text: str
    buy_tree_json: str
    sell_tree_json: str
    config_json: str = "{}"
    created_at: datetime = SQLField(default_factory=lambda: datetime.now(timezone.utc))

    def to_strategy_out(self) -> "StrategyOut":
        buy_tree = json.loads(self.buy_tree_json)
        sell_tree = json.loads(self.sell_tree_json)
        config = json.loads(self.config_json) if self.config_json else {}
        return StrategyOut(
            id=self.id,  # type: ignore[arg-type]
            user_text=self.user_text,
            parsed_config={
                "buy_tree": buy_tree,
                "sell_tree": sell_tree,
                **config,
            },
            created_at=self.created_at.isoformat(),
        )


class StrategyOut(BaseModel):
    id: int
    user_text: str
    parsed_config: dict
    created_at: str
