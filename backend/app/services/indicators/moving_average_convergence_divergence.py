import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class MovingAverageConvergenceDivergenceIndicator(BaseIndicator):
    def __init__(self, fast: int = 12, slow: int = 26, signal: int = 9):
        self.fast = fast
        self.slow = slow
        self.signal = signal
        self.outputs = (
            f"macd_{fast}_{slow}_{signal}",
            f"macd_signal_{fast}_{slow}_{signal}",
            f"macd_histogram_{fast}_{slow}_{signal}",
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

    def description(self) -> str:
        return f"""Moving Average Convergence Divergence (MACD), a momentum-and-trend indicator built from the spread between a fast EMA and a slow EMA, plus a smoothed signal line.

1. Params:
   Fast EMA period (fast) Controls the more responsive exponential average; default {self.fast}.
   Slow EMA period (slow) Controls the broader trend average; default {self.slow}.
   Signal period (signal) Controls the smoothing applied to MACD itself; default {self.signal}.

2. Inputs:
   Close price (close) Provides the price series for all EMA calculations.

3. Outputs:
   MACD line ({self.outputs[0]}) The spread between the fast EMA and the slow EMA.
   Signal line ({self.outputs[1]}) The EMA of the MACD line used as a trigger reference.
   Histogram ({self.outputs[2]}) The distance between the MACD line and the signal line.

4. Interpretation:
   1. Read MACD in order: zero line for bias, signal line for timing, histogram for momentum change.
   2. Bullish when the MACD line is above zero and crosses above the signal line, because short-term momentum is outperforming the broader trend and accelerating.
   3. Bearish when the MACD line is below zero and crosses below the signal line, because downside momentum is dominating and accelerating.
   4. If MACD is above zero but falls below the signal line, that often means the uptrend is still intact but losing momentum; the reverse logic applies below zero.
   5. The histogram adds nuance: expanding bars show increasing momentum in the current direction, while shrinking bars show that momentum is fading even before a line crossover occurs.
   6. MACD is generally cleaner in trending environments and more vulnerable to whipsaws in sideways markets, so it benefits from support or resistance context."""
