import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class AccumulationDistributionIndicatorLine(BaseIndicator):
    outputs = ("adl",)

    def description(self) -> str:
        return """1. Accumulation/Distribution Line (ADL, A/D Line), a cumulative volume-flow indicator that tracks whether trading activity is more consistent with accumulation or distribution.

2. Params:
   None.

3. Inputs:
   High price (high) Provides the upper bound of the candle range.
   Low price (low) Provides the lower bound of the candle range.
   Close price (close) Shows where the market finished within the candle range.
   Volume (volume) Weights each period's money-flow contribution.

4. Outputs:
   Accumulation/Distribution Line (adl) The cumulative money-flow line built from close location value and volume.

5. Interpretation:
   1. Start with the ADL slope to see whether volume is backing buyers or sellers.
   2. Bullish when ADL is rising together with price, which suggests demand is participating in the advance rather than price drifting up on weak conviction.
   3. Bearish when ADL is falling together with price, which suggests supply is confirming the decline.
   4. Look for divergence next: if price makes a new high while ADL fails to confirm, the uptrend may be weakening; if price makes a new low while ADL holds up better, selling pressure may be fading.
   5. Use ADL mainly as confirmation for trend quality and breakout quality, not as a standalone timing trigger.
   6. Be careful around gaps or distorted candle ranges, because the close location value can become noisy when intraperiod structure matters more than the final close location."""

    def compute(self, df: pd.DataFrame) -> dict[str, pd.Series]:
        high, low, close, volume = (
            df[Column.HIGH],
            df[Column.LOW],
            df[Column.CLOSE],
            df[Column.VOLUME],
        )

        clv = ((close - low) - (high - close)) / (high - low)
        clv = clv.fillna(0.0)
        adl = (clv * volume).cumsum()

        return {self.outputs[0]: adl}
