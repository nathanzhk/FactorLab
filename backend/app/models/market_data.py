from datetime import date, datetime, timezone

from pydantic import BaseModel
from sqlalchemy import JSON, Index
from sqlmodel import Column, Field, SQLModel


class OHLCVBar(BaseModel):
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float


class OHLCVRequest(BaseModel):
    symbol: str
    timeframe: str
    start_date: date
    end_date: date
    limit: int | None = None


class OHLCVResponse(BaseModel):
    symbol: str
    timeframe: str
    bars: list[OHLCVBar]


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
