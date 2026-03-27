import pandas as pd
from services.indicator import BaseIndicator


class MACDIndicator(BaseIndicator):
    required_columns = ("close",)
    output_columns = ("macd", "macd_signal", "macd_hist")

    def description(self) -> str:
        return "MACD (fast=12, slow=26, signal=9)"

    def calculate(self, df: pd.DataFrame) -> pd.DataFrame:
        ema12 = df["close"].ewm(span=12, adjust=False).mean()
        ema26 = df["close"].ewm(span=26, adjust=False).mean()
        macd = ema12 - ema26
        signal = macd.ewm(span=9, adjust=False).mean()
        hist = macd - signal

        return pd.DataFrame({
            "macd": macd,
            "macd_signal": signal,
            "macd_hist": hist,
        }, index=df.index)