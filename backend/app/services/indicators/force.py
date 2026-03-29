import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class ForceIndicator(BaseIndicator):
    def __init__(self, period: int = 13):
        self.period = period
        self.outputs = (f"fi_{period}",)

    def description(self) -> str:
        return f"""1. Force Index (FI, Force Index), a volume-adjusted momentum indicator that measures how much force buyers or sellers are putting behind each price change.

2. Params:
   Smoothing period (period) Controls the EMA smoothing applied to raw force values; default {self.period}.

3. Inputs:
   Close price (close) Provides the period-to-period price change that drives directional force.
   Volume (volume) Scales each price change by trading participation.

4. Outputs:
   Force Index ({self.outputs[0]}) The smoothed price-change-times-volume series.

5. Interpretation:
   1. Read Force Index by first checking its sign: values above zero indicate net bullish force, and values below zero indicate net bearish force.
   2. Bullish when Force Index stays positive while price trends higher, because the advance is being supported by expanding participation or stronger buying pressure.
   3. Bearish when Force Index stays negative while price trends lower, because the decline is being reinforced by sellers.
   4. Sharp spikes can highlight thrust moves, but they also need context because one-off volume bursts can fade quickly.
   5. Divergence matters: if price pushes to a new high while Force Index weakens, the rally may be losing commitment; if price falls to a new low while Force Index improves, downside force may be exhausting.
   6. Force Index is best used as a confirmation tool for momentum and participation rather than a standalone trigger in noisy sideways markets."""

    def compute(self, df: pd.DataFrame) -> dict[str, pd.Series]:
        close, volume = df[Column.CLOSE], df[Column.VOLUME]

        raw = close.diff() * volume
        fi = raw.ewm(span=self.period, adjust=False).mean()

        return {self.outputs[0]: fi}
