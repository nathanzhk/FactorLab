import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class DonchianChannelsBandsIndicator(BaseIndicator):
    def __init__(self, period: int = 20):
        self.period = period
        self.outputs = (
            f"dc_upper_{period}",
            f"dc_middle_{period}",
            f"dc_lower_{period}",
        )

    def description(self) -> str:
        return (
            f"Donchian Channels (period={self.period}). "
            "Plots the highest high and lowest low over N periods, forming a "
            "price channel. Breakout above the upper band signals potential long "
            "entry; breakout below the lower band signals potential short entry. "
            "The classic Turtle Trading system used 20-period Donchian breakouts. "
            "Use for breakout and trend-following strategies."
        )

    def compute(self, df: pd.DataFrame) -> dict[str, pd.Series]:
        high, low = df[Column.HIGH], df[Column.LOW]

        upper = high.rolling(self.period).max()
        lower = low.rolling(self.period).min()
        middle = (upper + lower) / 2

        return {
            self.outputs[0]: upper,
            self.outputs[1]: middle,
            self.outputs[2]: lower,
        }
