import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class StochasticOscillatorKDJIndicator(BaseIndicator):
    def __init__(self, period: int = 9, k_smooth: int = 3, d_smooth: int = 3):
        self.period = period
        self.k_smooth = k_smooth
        self.d_smooth = d_smooth
        self.outputs = ("kdj_k", "kdj_d", "kdj_j")

    def description(self) -> str:
        return (
            f"KDJ (Stochastic Oscillator, period={self.period}, "
            f"K_smooth={self.k_smooth}, D_smooth={self.d_smooth}). "
            "A momentum oscillator more sensitive than RSI, measuring closing "
            "price position relative to the high-low range. K above 80 or J above "
            "100 indicates overbought; K below 20 or J below 0 indicates oversold. "
            "K crossing above D is a buy signal; crossing below is a sell signal. "
            "Best for short-term trading in ranging markets."
        )

    def compute(self, df: pd.DataFrame) -> dict[str, pd.Series]:
        high, low, close = df[Column.HIGH], df[Column.LOW], df[Column.CLOSE]

        lowest = low.rolling(self.period).min()
        highest = high.rolling(self.period).max()
        rsv = 100 * (close - lowest) / (highest - lowest)
        k = rsv.ewm(span=self.k_smooth, adjust=False).mean()
        d = k.ewm(span=self.d_smooth, adjust=False).mean()
        j = 3 * k - 2 * d

        return {self.outputs[0]: k, self.outputs[1]: d, self.outputs[2]: j}
