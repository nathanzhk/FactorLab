import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class WilliamsRIndicator(BaseIndicator):

    def __init__(self, period: int = 14):
        self.period = period
        self.columns = (f"williams_r_{period}",)

    def description(self) -> str:
        return (
            f"Williams %R (period={self.period}). "
            "Momentum oscillator ranging from -100 to 0, measuring the closing "
            "price relative to the highest high over the lookback period. "
            "Above -20 indicates overbought; below -80 indicates oversold. "
            "Similar to the Stochastic oscillator but inverted. "
            "Use for timing entries and exits in both trending and ranging markets."
        )

    def calculate(self, df: pd.DataFrame) -> pd.Series:
        highest = df[Column.HIGH].rolling(self.period).max()
        lowest = df[Column.LOW].rolling(self.period).min()
        return -100 * (highest - df[Column.CLOSE]) / (highest - lowest)
