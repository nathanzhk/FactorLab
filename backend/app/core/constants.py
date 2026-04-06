from enum import Enum, StrEnum


class Interval(Enum):
    MIN_1 = ("1m", "1m")
    MIN_5 = ("5m", "5m")
    MIN_15 = ("15m", "15m")
    MIN_30 = ("30m", "30m")
    HOUR_1 = ("1h", "1h")
    DAY_1 = ("1d", "1d")
    WEEK_1 = ("1w", "1wk")
    MONTH_1 = ("1M", "1mo")

    def __init__(self, binance_value: str, yfinance_value: str):
        self.binance_value = binance_value
        self.yfinance_value = yfinance_value


class Column(StrEnum):
    OPEN = "open"
    HIGH = "high"
    LOW = "low"
    CLOSE = "close"
    VOLUME = "volume"
    DATETIME = "datetime"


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
    MESSAGE = "message"
    STRATEGY_UPDATE = "strategy_update"
    CANDLES = "candles"


class BacktestStatus(StrEnum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


DEFAULT_COMMISSION_RATE = 0.001
DEFAULT_SLIPPAGE_RATE = 0.0005

TIMEZONE = "America/New_York"
