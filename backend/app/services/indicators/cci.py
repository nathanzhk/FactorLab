import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class CCIIndicator(BaseIndicator):

    def __init__(self, period: int = 20):
        self.period = period
        self.columns = (f"cci_{period}",)

    def description(self) -> str:
        return (
            f"CCI (Commodity Channel Index, period={self.period}). "
            "Measures how far the price deviates from its statistical mean. "
            "Above +100 indicates overbought or strong uptrend; below -100 "
            "indicates oversold or strong downtrend. Zero-line crossovers can "
            "signal trend changes. Use for identifying cyclical turns in both "
            "trending and ranging markets."
        )

    def calculate(self, df: pd.DataFrame) -> pd.Series:
        typical_price = (df[Column.HIGH] + df[Column.LOW] + df[Column.CLOSE]) / 3
        sma = typical_price.rolling(self.period).mean()
        mad = typical_price.rolling(self.period).apply(
            lambda x: (x - x.mean()).abs().mean(), raw=True
        )
        return (typical_price - sma) / (0.015 * mad)
