from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy import JSON
from sqlmodel import Column, Field as SQLField, SQLModel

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


class Strategy(SQLModel, table=True):
    id: int | None = SQLField(default=None, primary_key=True)
    user_text: str
    parsed_config: dict = SQLField(sa_column=Column(JSON))
    created_at: datetime = SQLField(
        default_factory=lambda: datetime.now(timezone.utc)
    )
