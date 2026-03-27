import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class RSIIndicator(BaseIndicator):

    def __init__(self, period: int = 14):
        self.period = period
        self.columns = (f"rsi_{period}",)

    def description(self) -> str:
        return (
            f"RSI (Relative Strength Index, period={self.period}). "
            "Measures overbought/oversold conditions on a 0-100 scale. "
            "Above 70 suggests overbought (potential sell); below 30 suggests "
            "oversold (potential buy). Divergence between RSI and price often "
            "precedes reversals. Common periods: 6 (short-term), 14 (default), "
            "24 (long-term). Works best in ranging markets."
        )

    def calculate(self, df: pd.DataFrame) -> pd.Series:
        delta = df[Column.CLOSE].diff()
        gain = delta.clip(lower=0)
        loss = -delta.clip(upper=0)

        avg_gain = gain.ewm(alpha=1 / self.period, min_periods=self.period, adjust=False).mean()
        avg_loss = loss.ewm(alpha=1 / self.period, min_periods=self.period, adjust=False).mean()

        return 100 - (100 / (1 + avg_gain / avg_loss))
