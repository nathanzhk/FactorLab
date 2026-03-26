from enum import StrEnum


class Timeframe(StrEnum):
    M1 = "1m"
    M5 = "5m"
    M15 = "15m"
    H1 = "1h"
    H4 = "4h"
    D1 = "1d"


class OrderSide(StrEnum):
    BUY = "BUY"
    SELL = "SELL"


class SSEEventType(StrEnum):
    THINKING = "thinking"
    TRADE = "trade"
    PROGRESS = "progress"
    RESULT = "result"
    SUGGESTION = "suggestion"
    ERROR = "error"


class BacktestStatus(StrEnum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


DEFAULT_COMMISSION_RATE = 0.001
DEFAULT_SLIPPAGE_RATE = 0.0005
