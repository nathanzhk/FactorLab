import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class StochasticRelativeStrengthIndicator(BaseIndicator):
    def __init__(self, period: int = 14, k_smooth: int = 3, d_smooth: int = 3):
        self.period = period
        self.k_smooth = k_smooth
        self.d_smooth = d_smooth
        self.outputs = (
            f"stoch_rsi_k_{period}_{k_smooth}_{d_smooth}",
            f"stoch_rsi_d_{period}_{k_smooth}_{d_smooth}",
        )

    def compute(self, df: pd.DataFrame) -> dict[str, pd.Series]:
        close = df[Column.CLOSE]

        delta = close.diff()
        gain = delta.clip(lower=0)
        loss = -delta.clip(upper=0)

        alpha = 1 / self.period
        avg_gain = gain.ewm(alpha=alpha, min_periods=self.period, adjust=False).mean()
        avg_loss = loss.ewm(alpha=alpha, min_periods=self.period, adjust=False).mean()

        rsi = 100 - (100 / (1 + avg_gain / avg_loss))

        rsi_min = rsi.rolling(self.period).min()
        rsi_max = rsi.rolling(self.period).max()
        stoch_rsi = (rsi - rsi_min) / (rsi_max - rsi_min).replace(0, 1e-10)

        k = stoch_rsi.rolling(self.k_smooth).mean()
        d = k.rolling(self.d_smooth).mean()

        return {self.outputs[0]: k, self.outputs[1]: d}

    def description(self) -> str:
        return f"""Stochastic RSI (StochRSI), a momentum oscillator that applies the stochastic formula to RSI values, making it more sensitive than standard RSI.

1. Params:
   RSI lookback period (period) Controls the RSI window and the stochastic normalization window; default {self.period}.
   K smoothing period (k_smooth) Controls the smoothing applied to the raw StochRSI reading to produce K; default {self.k_smooth}.
   D smoothing period (d_smooth) Controls the smoothing applied to K to produce D; default {self.d_smooth}.

2. Inputs:
   Close price (close) Provides the price changes used to derive RSI before stochastic normalization.

3. Outputs:
   StochRSI K line ({self.outputs[0]}) The faster smoothed StochRSI line.
   StochRSI D line ({self.outputs[1]}) The slower confirmation line for StochRSI.

4. Interpretation:
   1. Read StochRSI as a second-derivative style momentum tool: it does not just ask whether momentum is strong or weak, but whether RSI itself is near its own recent extremes.
   2. Bullish when K crosses above D from a lower region and the oscillator lifts away from oversold territory, because momentum is re-accelerating upward from a weak state.
   3. Bearish when K crosses below D from an upper region and the oscillator falls away from overbought territory, because momentum is rolling over from a strong state.
   4. The 0.8 and 0.2 zones are useful context points, but because StochRSI is very sensitive, these extremes can be reached frequently and should not be treated as automatic reversal calls.
   5. Compared with RSI, StochRSI gives earlier and more frequent signals, which helps in slow or low-volatility markets but also increases noise.
   6. Use StochRSI for fine-tuning entries and exits after a broader directional bias has already been established with trend or structure tools."""
