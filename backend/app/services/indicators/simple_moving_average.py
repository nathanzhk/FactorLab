import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class SimpleMovingAverageIndicator(BaseIndicator):
    def __init__(self, period: int = 20):
        self.period = period
        self.outputs = (f"sma_{self.period}",)

    def description(self) -> str:
        return (
            f"SMA (Simple Moving Average, period={self.period}). "
            "Identifies trend direction: price above SMA suggests bullish trend, "
            "below suggests bearish. Golden cross (short-term SMA crossing above "
            "long-term SMA) signals buying opportunity; death cross signals selling. "
            "Common periods: 5 (short-term), 20 (mid-term), 60 (long-term)."
        )

    def compute(self, df: pd.DataFrame) -> dict[str, pd.Series]:
        close = df[Column.CLOSE]

        sma = close.rolling(self.period).mean()

        return {self.outputs[0]: sma}
