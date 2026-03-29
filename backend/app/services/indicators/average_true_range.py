import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class AverageTrueRangeIndicator(BaseIndicator):
    def __init__(self, period: int = 14):
        self.period = period
        self.outputs = (f"atr_{period}",)

    def description(self) -> str:
        return (
            f"ATR (Average True Range, period={self.period}). "
            "Measures market volatility by averaging the true range (max of "
            "high-low, |high-prev_close|, |low-prev_close|) over N periods. "
            "Higher ATR means higher volatility. Use for setting stop-loss "
            "distances (e.g., 2x ATR trailing stop), position sizing, and "
            "filtering low-volatility periods. Not directional — it only "
            "measures magnitude of price movement."
        )

    def compute(self, df: pd.DataFrame) -> dict[str, pd.Series]:
        high, low, close = df[Column.HIGH], df[Column.LOW], df[Column.CLOSE]

        tr1 = high - low
        tr2 = (high - close.shift(1)).abs()
        tr3 = (low - close.shift(1)).abs()
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.ewm(
            alpha=1 / self.period, min_periods=self.period, adjust=False
        ).mean()

        return {self.outputs[0]: atr}
