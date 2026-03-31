import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class TripleExponentialAverageIndicator(BaseIndicator):
    def __init__(self, period: int = 15, signal_period: int = 9):
        self.period = period
        self.signal_period = signal_period
        self.outputs = (f"trix_{period}_{signal_period}", f"trix_signal_{period}_{signal_period}")

    def compute(self, df: pd.DataFrame) -> dict[str, pd.Series]:
        close = df[Column.CLOSE]

        ema1 = close.ewm(span=self.period, adjust=False).mean()
        ema2 = ema1.ewm(span=self.period, adjust=False).mean()
        ema3 = ema2.ewm(span=self.period, adjust=False).mean()
        trix = 100 * ema3.pct_change()
        signal = trix.ewm(span=self.signal_period, adjust=False).mean()

        return {self.outputs[0]: trix, self.outputs[1]: signal}

    def description(self) -> str:
        return f"""Triple Exponential Average Oscillator (TRIX), a triple-smoothed momentum oscillator that filters smaller price fluctuations so the underlying trend is easier to judge.

1. Params:
   TRIX period (period) Controls the triple EMA smoothing length used to build TRIX; default {self.period}.
   Signal period (signal_period) Controls the smoothing applied to TRIX itself to form the signal line; default {self.signal_period}.

2. Inputs:
   Close price (close) Provides the price series used in all exponential smoothing stages.

3. Outputs:
   TRIX line ({self.outputs[0]}) The rate of change of the triple-smoothed EMA.
   TRIX signal line ({self.outputs[1]}) The smoothed reference line used for crossover analysis.

4. Interpretation:
   1. Read TRIX in stages: first check whether it is above or below zero, then compare it with its signal line to detect shorter-term shifts.
   2. Bullish when TRIX is above zero, because the underlying smoothed trend is rising, and it becomes more actionable when TRIX also crosses above its signal line.
   3. Bearish when TRIX is below zero, because the underlying smoothed trend is falling, and it becomes more actionable when TRIX also crosses below its signal line.
   4. If TRIX remains on one side of zero but crosses against its signal line, that often points to a momentum slowdown inside the existing trend rather than a complete trend reversal.
   5. The triple smoothing removes a meaningful amount of noise, which can make TRIX cleaner than faster oscillators, but that same smoothing also introduces lag.
   6. TRIX is useful when you want a momentum read that emphasizes cleaner trend structure over early but noisy reversals."""
