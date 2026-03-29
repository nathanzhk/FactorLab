import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class WilliamsPercentRIndicator(BaseIndicator):
    def __init__(self, period: int = 14):
        self.period = period
        self.outputs = (f"williams_r_{period}",)

    def description(self) -> str:
        return (
            f"Williams %R (period={self.period}). "
            "Momentum oscillator ranging from -100 to 0, measuring the closing "
            "price relative to the highest high over the lookback period. "
            "Above -20 indicates overbought; below -80 indicates oversold. "
            "Similar to the Stochastic oscillator but inverted. "
            "Use for timing entries and exits in both trending and ranging markets."
        )

    def compute(self, df: pd.DataFrame) -> dict[str, pd.Series]:
        high, low, close = df[Column.HIGH], df[Column.LOW], df[Column.CLOSE]

        highest = high.rolling(self.period).max()
        lowest = low.rolling(self.period).min()
        williams_r = -100 * (highest - close) / (highest - lowest)

        return {self.outputs[0]: williams_r}
