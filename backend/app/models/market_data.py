from datetime import date, datetime

from pydantic import BaseModel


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
