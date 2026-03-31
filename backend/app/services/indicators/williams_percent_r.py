import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class WilliamsPercentRIndicator(BaseIndicator):
    def __init__(self, period: int = 14):
        self.period = period
        self.outputs = (f"williams_r_{period}",)

    def compute(self, df: pd.DataFrame) -> dict[str, pd.Series]:
        high, low, close = df[Column.HIGH], df[Column.LOW], df[Column.CLOSE]

        highest = high.rolling(self.period).max()
        lowest = low.rolling(self.period).min()
        williams_r = -100 * (highest - close) / (highest - lowest).replace(0, 1e-10)

        return {self.outputs[0]: williams_r}

    def description(self) -> str:
        return f"""Williams Percent Range (Williams %R, %R), a range-position momentum oscillator that shows where the close sits relative to the highest high and lowest low of the lookback window.

1. Params:
   Lookback period (period) Controls the recent high-low range used for normalization; default {self.period}.

2. Inputs:
   High price (high) Defines the recent range high.
   Low price (low) Defines the recent range low.
   Close price (close) Shows the final position inside the recent range.

3. Outputs:
   Williams percent range ({self.outputs[0]}) The oscillator that ranges from -100 to 0 and expresses close location inside the recent range.

4. Interpretation:
   1. Read Williams %R by starting with range position: values near 0 mean the close is near the top of the recent range, while values near -100 mean the close is near the bottom.
   2. Bullish when %R rises from lower levels and pushes back toward the upper part of the range, because price is beginning to close stronger relative to recent action.
   3. Bearish when %R falls from higher levels and pushes back toward the lower part of the range, because price is beginning to close weaker.
   4. The -20 and -80 zones provide context for stretched conditions, but like other oscillators they are not automatic reversal signals in strong trends.
   5. A move back out of an extreme zone can be a more useful timing clue than the extreme itself, especially when paired with support, resistance, or trend direction.
   6. Williams %R works well for entry timing and short-term momentum shifts, but it becomes noisy if used alone during persistent directional trends."""
