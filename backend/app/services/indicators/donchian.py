import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class DonchianChannelIndicator(BaseIndicator):

    def __init__(self, period: int = 20):
        self.period = period
        self.columns = (
            f"donchian_upper_{period}",
            f"donchian_middle_{period}",
            f"donchian_lower_{period}",
        )

    def description(self) -> str:
        return (
            f"Donchian Channel (period={self.period}). "
            "Plots the highest high and lowest low over N periods, forming a "
            "price channel. Breakout above the upper band signals potential long "
            "entry; breakout below the lower band signals potential short entry. "
            "The classic Turtle Trading system used 20-period Donchian breakouts. "
            "Use for breakout and trend-following strategies."
        )

    def calculate(self, df: pd.DataFrame) -> pd.DataFrame:
        upper = df[Column.HIGH].rolling(self.period).max()
        lower = df[Column.LOW].rolling(self.period).min()
        middle = (upper + lower) / 2

        return pd.DataFrame(
            {
                f"donchian_upper_{self.period}": upper,
                f"donchian_middle_{self.period}": middle,
                f"donchian_lower_{self.period}": lower,
            },
            index=df.index,
        )
