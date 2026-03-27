import pandas as pd
from services.indicator import BaseIndicator


class RSIIndicator(BaseIndicator):
    required_columns = ("close",)

    def __init__(self, period: int = 14):
        self.period = period
        self.output_columns = (f"rsi{period}",)

    def description(self) -> str:
        return f"Relative Strength Index (period={self.period})"

    def calculate(self, df: pd.DataFrame) -> pd.Series:
        delta = df["close"].diff()
        gain = delta.clip(lower=0)
        loss = -delta.clip(upper=0)

        avg_gain = gain.rolling(self.period).mean()
        avg_loss = loss.rolling(self.period).mean()

        rs = avg_gain / avg_loss
        return 100 - (100 / (1 + rs))