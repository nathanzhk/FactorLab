import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class ExponentialMovingAverageIndicator(BaseIndicator):
    def __init__(self, period: int = 20):
        self.period = period
        self.outputs = (f"ema_{period}",)

    def description(self) -> str:
        return (
            f"EMA (Exponential Moving Average, period={self.period}). "
            "Gives more weight to recent prices than SMA, making it more "
            "responsive to new information. Use for trend-following strategies "
            "where faster reaction to price changes is desired. "
            "Common periods: 12 and 26 (used in MACD), 20 (swing trading), "
            "50 and 200 (long-term trend)."
        )

    def compute(self, df: pd.DataFrame) -> dict[str, pd.Series]:
        close = df[Column.CLOSE]

        ema = close.ewm(span=self.period, adjust=False).mean()

        return {self.outputs[0]: ema}
