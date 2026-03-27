import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class MACDIndicator(BaseIndicator):

    def __init__(self, fast: int = 12, slow: int = 26, signal: int = 9):
        self.fast = fast
        self.slow = slow
        self.signal = signal
        self.columns = ("macd", "macd_signal", "macd_hist")

    def description(self) -> str:
        return (
            f"MACD (Moving Average Convergence Divergence, "
            f"fast={self.fast}, slow={self.slow}, signal={self.signal}). "
            "Captures trend reversals and momentum shifts. "
            "Bullish signal when MACD crosses above the signal line; "
            "bearish when it crosses below. Histogram expansion indicates "
            "strengthening momentum; contraction indicates weakening. "
            "Best used in trending markets; less reliable in sideways ranges."
        )

    def calculate(self, df: pd.DataFrame) -> pd.DataFrame:
        ema_fast = df[Column.CLOSE].ewm(span=self.fast, adjust=False).mean()
        ema_slow = df[Column.CLOSE].ewm(span=self.slow, adjust=False).mean()
        macd = ema_fast - ema_slow
        signal = macd.ewm(span=self.signal, adjust=False).mean()
        hist = macd - signal

        return pd.DataFrame(
            {"macd": macd, "macd_signal": signal, "macd_hist": hist},
            index=df.index,
        )
