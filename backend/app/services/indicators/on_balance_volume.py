import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class OnBalanceVolumeIndicator(BaseIndicator):
    outputs = ("obv",)

    def description(self) -> str:
        return """1. On-Balance Volume (OBV), a cumulative volume indicator that tests whether volume is flowing with rising prices or with falling prices.

2. Params:
   None.

3. Inputs:
   Close price (close) Determines whether each period's volume is added, subtracted, or ignored.
   Volume (volume) Provides the running contribution to the OBV line.

4. Outputs:
   On-Balance Volume (obv) The cumulative volume line that rises on up closes and falls on down closes.

5. Interpretation:
   1. Start with the OBV slope, not its absolute level.
   2. Bullish when OBV is rising along with price, because volume is participating in the advance and helping validate the move.
   3. Bearish when OBV is falling along with price, because volume is confirming distribution rather than resisting it.
   4. The most valuable signal often comes from divergence: if price continues higher while OBV stalls or falls, the rally may be losing sponsorship; if price falls while OBV stabilizes, the selloff may be weakening.
   5. OBV is best used as a confirmation tool for trend quality and breakout quality, not as a precision timing indicator by itself.
   6. Because OBV is cumulative, isolated volume spikes can affect the line for a while, so interpretation should emphasize sustained direction and divergence rather than one-day anomalies."""

    def compute(self, df: pd.DataFrame) -> dict[str, pd.Series]:
        close, volume = df[Column.CLOSE], df[Column.VOLUME]

        direction = close.diff().apply(lambda x: 1 if x > 0 else (-1 if x < 0 else 0))
        obv = (direction * volume).cumsum()

        return {self.outputs[0]: obv}
