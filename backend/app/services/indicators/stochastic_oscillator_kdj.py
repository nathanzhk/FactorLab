import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class StochasticOscillatorKDJIndicator(BaseIndicator):
    def __init__(self, period: int = 9, k_smooth: int = 3, d_smooth: int = 3):
        self.period = period
        self.k_smooth = k_smooth
        self.d_smooth = d_smooth
        self.outputs = (
            f"kdj_k_{period}_{k_smooth}_{d_smooth}",
            f"kdj_d_{period}_{k_smooth}_{d_smooth}",
            f"kdj_j_{period}_{k_smooth}_{d_smooth}",
        )

    def compute(self, df: pd.DataFrame) -> dict[str, pd.Series]:
        high, low, close = df[Column.HIGH], df[Column.LOW], df[Column.CLOSE]

        lowest = low.rolling(self.period).min()
        highest = high.rolling(self.period).max()
        rsv = 100 * (close - lowest) / (highest - lowest).replace(0, 1e-10)
        k = rsv.ewm(alpha=1 / self.k_smooth, adjust=False).mean()
        d = k.ewm(alpha=1 / self.d_smooth, adjust=False).mean()
        j = 3 * k - 2 * d

        return {self.outputs[0]: k, self.outputs[1]: d, self.outputs[2]: j}

    def description(self) -> str:
        return f"""KDJ Oscillator (KDJ, Stochastic Oscillator KDJ), a range-based momentum oscillator that tracks where the close sits inside the recent high-low window and then smooths that information into K, D, and J lines.

1. Params:
   Lookback period (period) Controls the recent high-low window used for the raw stochastic value; default {self.period}.
   K smoothing period (k_smooth) Controls the smoothing applied to the raw stochastic value to produce K; default {self.k_smooth}.
   D smoothing period (d_smooth) Controls the smoothing applied to K to produce D; default {self.d_smooth}.

2. Inputs:
   High price (high) Defines the top of the recent trading range.
   Low price (low) Defines the bottom of the recent trading range.
   Close price (close) Shows where price finished inside that recent range.

3. Outputs:
   K line ({self.outputs[0]}) The faster smoothed stochastic line.
   D line ({self.outputs[1]}) The slower smoothed confirmation line.
   J line ({self.outputs[2]}) A more sensitive derived line that exaggerates the spread between K and D.

4. Interpretation:
   1. Read KDJ by first asking where the close is sitting inside the recent range, because that is the core of the oscillator's message.
   2. Bullish when K rises above D from a lower zone and the lines continue climbing, because price is starting to close stronger within its recent range.
   3. Bearish when K falls below D from a higher zone and the lines continue declining, because price is starting to close weaker within its recent range.
   4. The 80 and 20 regions provide context for stretched conditions, while the J line adds sensitivity and can flag very aggressive momentum bursts beyond the normal K and D bounds.
   5. Because KDJ is sensitive, it can generate early signals in short-term swings, but that sensitivity also means more noise and more false turns in trendless markets.
   6. Use KDJ mainly for timing within an existing context, especially in ranges or pullbacks, and rely on trend filters when the market is strongly directional."""
