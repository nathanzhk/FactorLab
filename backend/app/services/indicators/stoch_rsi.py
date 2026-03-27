import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class StochRSIIndicator(BaseIndicator):

    def __init__(self, period: int = 14, k_smooth: int = 3, d_smooth: int = 3):
        self.period = period
        self.k_smooth = k_smooth
        self.d_smooth = d_smooth
        self.columns = ("stoch_rsi_k", "stoch_rsi_d")

    def description(self) -> str:
        return (
            f"StochRSI (Stochastic RSI, period={self.period}, "
            f"K_smooth={self.k_smooth}, D_smooth={self.d_smooth}). "
            "Applies the Stochastic oscillator formula to RSI values instead of "
            "price, producing an even more sensitive momentum indicator. "
            "Above 0.8 indicates overbought; below 0.2 indicates oversold. "
            "K crossing above D is bullish; crossing below is bearish. "
            "Use when RSI alone is not generating enough signals in low-volatility markets."
        )

    def calculate(self, df: pd.DataFrame) -> pd.DataFrame:
        delta = df[Column.CLOSE].diff()
        gain = delta.clip(lower=0)
        loss = -delta.clip(upper=0)

        alpha = 1 / self.period
        avg_gain = gain.ewm(alpha=alpha, min_periods=self.period, adjust=False).mean()
        avg_loss = loss.ewm(alpha=alpha, min_periods=self.period, adjust=False).mean()

        rsi = 100 - (100 / (1 + avg_gain / avg_loss))

        rsi_min = rsi.rolling(self.period).min()
        rsi_max = rsi.rolling(self.period).max()
        stoch_rsi = (rsi - rsi_min) / (rsi_max - rsi_min)

        k = stoch_rsi.rolling(self.k_smooth).mean()
        d = k.rolling(self.d_smooth).mean()

        return pd.DataFrame(
            {"stoch_rsi_k": k, "stoch_rsi_d": d},
            index=df.index,
        )
