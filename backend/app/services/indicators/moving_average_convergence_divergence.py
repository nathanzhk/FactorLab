import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class MovingAverageConvergenceDivergenceIndicator(BaseIndicator):
    def __init__(self, fast: int = 12, slow: int = 26, signal: int = 9):
        self.fast = fast
        self.slow = slow
        self.signal = signal
        self.outputs = ("macd", "macd_signal", "macd_histogram")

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

    def compute(self, df: pd.DataFrame) -> dict[str, pd.Series]:
        close = df[Column.CLOSE]

        ema_fast = close.ewm(span=self.fast, adjust=False).mean()
        ema_slow = close.ewm(span=self.slow, adjust=False).mean()
        macd = ema_fast - ema_slow
        signal = macd.ewm(span=self.signal, adjust=False).mean()
        histogram = macd - signal

        return {
            self.outputs[0]: macd,
            self.outputs[1]: signal,
            self.outputs[2]: histogram,
        }
