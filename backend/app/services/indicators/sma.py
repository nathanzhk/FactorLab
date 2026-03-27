import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class SMAIndicator(BaseIndicator):

    def __init__(self, period: int = 20):
        self.period = period
        self.columns = (f"sma_{self.period}",)

    def description(self) -> str:
        return (
            f"SMA (Simple Moving Average, period={self.period}). "
            "Identifies trend direction: price above SMA suggests bullish trend, "
            "below suggests bearish. Golden cross (short-term SMA crossing above "
            "long-term SMA) signals buying opportunity; death cross signals selling. "
            "Common periods: 5 (short-term), 20 (mid-term), 60 (long-term)."
        )

    def calculate(self, df: pd.DataFrame) -> pd.Series:
        return df[Column.CLOSE].rolling(self.period).mean()
