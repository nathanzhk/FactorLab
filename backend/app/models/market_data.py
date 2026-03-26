from datetime import date, datetime, timezone

from pydantic import BaseModel
from sqlmodel import SQLModel, Field, Column
from sqlalchemy import JSON, Index


class OHLCVBar(BaseModel):
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float


class MarketDataCache(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    symbol: str
    timeframe: str
    start_date: date
    end_date: date
    data_blob: list = Field(sa_column=Column(JSON))
    fetched_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    __table_args__ = (
        Index("ix_cache_lookup", "symbol", "timeframe", "start_date", "end_date"),
    )
