import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class VolumeWeightedAveragePriceIndicator(BaseIndicator):
    outputs = ("vwap",)

    def description(self) -> str:
        return """1. Volume-Weighted Average Price (VWAP), a volume-weighted benchmark price that shows where the market has traded on average after accounting for participation.

2. Params:
   None.

3. Inputs:
   High price (high) Contributes to the typical price used in VWAP.
   Low price (low) Contributes to the typical price used in VWAP.
   Close price (close) Contributes to the typical price used in VWAP.
   Volume (volume) Weights each typical price by actual trading size.

4. Outputs:
   Volume-weighted average price (vwap) The cumulative average price after weighting each period by volume.

5. Interpretation:
   1. Start with VWAP as a benchmark: it shows the average traded price after weighting by volume.
   2. Bullish when price is holding above VWAP, because current trading is occurring above the session's volume-weighted average and buyers are maintaining favorable positioning.
   3. Bearish when price is holding below VWAP, because trading is occurring below the average level paid by market participants in aggregate.
   4. Reclaims or rejections at VWAP can act like dynamic support or resistance, especially in intraday trading.
   5. VWAP is most informative for intraday context and execution quality; in that role, distance from VWAP helps frame whether the current move is extended or still trading around fair value.
   6. Because this implementation is cumulative, interpretation depends on the session structure of the input data; without session resets, VWAP can become less meaningful for multi-session directional decisions."""

    def compute(self, df: pd.DataFrame) -> dict[str, pd.Series]:
        high, low, close, volume = (
            df[Column.HIGH],
            df[Column.LOW],
            df[Column.CLOSE],
            df[Column.VOLUME],
        )

        typical_price = (high + low + close) / 3
        cum_tp_vol = (typical_price * volume).cumsum()
        cum_vol = volume.cumsum()
        vwap = cum_tp_vol / cum_vol

        return {self.outputs[0]: vwap}
