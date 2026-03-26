from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, field_validator
from sqlmodel import SQLModel, Field, Column
from sqlalchemy import JSON


class StrategyRequest(BaseModel):
    text: str
    language: Literal["en", "zh"] = "en"

    @field_validator("text")
    @classmethod
    def text_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("text must not be empty")
        return v


class StrategyCondition(BaseModel):
    indicator: str
    operator: Literal["<", ">", "<=", ">=", "==", "!="]
    value: float


class StrategyConfig(BaseModel):
    symbol: str
    timeframe: str
    entry_conditions: list[StrategyCondition]
    exit_conditions: list[StrategyCondition]
    take_profit: float
    stop_loss: float
    position_size: float
    filters: list[str] | None = None

    @field_validator("entry_conditions")
    @classmethod
    def entry_conditions_not_empty(cls, v: list) -> list:
        if not v:
            raise ValueError("entry_conditions must not be empty")
        return v


class Strategy(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    user_text: str
    parsed_config: dict = Field(sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
