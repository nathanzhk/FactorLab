import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class TRIXIndicator(BaseIndicator):

    def __init__(self, period: int = 15, signal_period: int = 9):
        self.period = period
        self.signal_period = signal_period
        self.columns = ("trix", "trix_signal")

    def description(self) -> str:
        return (
            f"TRIX (Triple Exponential Average, period={self.period}, "
            f"signal={self.signal_period}). "
            "Rate of change of a triple-smoothed EMA, filtering out minor "
            "price fluctuations to reveal underlying trends. "
            "TRIX crossing above zero is bullish; below zero is bearish. "
            "TRIX crossing its signal line provides earlier entry signals. "
            "Use when you need a lag-reduced trend indicator that ignores noise."
        )

    def calculate(self, df: pd.DataFrame) -> pd.DataFrame:
        ema1 = df[Column.CLOSE].ewm(span=self.period, adjust=False).mean()
        ema2 = ema1.ewm(span=self.period, adjust=False).mean()
        ema3 = ema2.ewm(span=self.period, adjust=False).mean()
        trix = 100 * ema3.pct_change()
        signal = trix.ewm(span=self.signal_period, adjust=False).mean()

        return pd.DataFrame(
            {"trix": trix, "trix_signal": signal},
            index=df.index,
        )
