import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class RateOfChangeIndicator(BaseIndicator):
    def __init__(self, period: int = 12):
        self.period = period
        self.outputs = (f"roc_{period}",)

    def description(self) -> str:
        return f"""1. Rate of Change (ROC), a momentum indicator that measures the percentage change in price relative to an earlier point in time.

2. Params:
   Lookback period (period) Controls how far back price is compared when measuring momentum; default {self.period}.

3. Inputs:
   Close price (close) Provides the current and lookback prices used in the percentage-change calculation.

4. Outputs:
   Rate of change ({self.outputs[0]}) The percentage momentum reading relative to the selected lookback period.

5. Interpretation:
   1. Start with the zero line: above zero means positive momentum, below zero means negative momentum.
   2. Bullish when ROC is positive and rising, because upside momentum is not only present but strengthening.
   3. Bearish when ROC is negative and falling, because downside momentum is strengthening.
   4. Crosses through zero can mark shifts in directional bias, but the quality of that shift depends on whether ROC continues moving away from zero or quickly snaps back.
   5. Extreme ROC readings can indicate stretched conditions, although what counts as extreme depends on the asset and timeframe.
   6. Divergence between ROC and price can warn that a trend is losing momentum before price fully reverses.
   7. ROC is simple and useful for momentum confirmation, but it can overreact in volatile markets and should usually be paired with trend or volatility context."""

    def compute(self, df: pd.DataFrame) -> dict[str, pd.Series]:
        close = df[Column.CLOSE]

        roc = 100 * (close - close.shift(self.period)) / close.shift(self.period)

        return {self.outputs[0]: roc}
