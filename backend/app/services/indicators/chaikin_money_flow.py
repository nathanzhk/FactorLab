import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class ChaikinMoneyFlowIndicator(BaseIndicator):
    def __init__(self, period: int = 20):
        self.period = period
        self.outputs = (f"cmf_{period}",)

    def description(self) -> str:
        return f"""1. Chaikin Money Flow (CMF), a volume-weighted money-flow oscillator that shows whether recent trading pressure has been dominated by accumulation or distribution.

2. Params:
   Lookback period (period) Controls how many periods are aggregated into the money-flow ratio; default {self.period}.

3. Inputs:
   High price (high) Defines the upper end of each candle range.
   Low price (low) Defines the lower end of each candle range.
   Close price (close) Determines whether the close sits toward the strong or weak side of the range.
   Volume (volume) Weights the close location by actual trading activity.

4. Outputs:
   Chaikin Money Flow ({self.outputs[0]}) The rolling money-flow ratio, where values above zero imply net accumulation and values below zero imply net distribution.

5. Interpretation:
   1. Read CMF by first asking whether money flow is net positive or net negative, because the zero line is the simplest divide between accumulation and distribution.
   2. Bullish when CMF holds above zero, especially if it rises while price is breaking higher, because the move is being supported by volume-weighted buying pressure.
   3. Bearish when CMF stays below zero, especially if it falls while price is breaking lower, because volume is flowing with sellers rather than against them.
   4. The next layer is persistence: a brief move above or below zero matters less than a sustained stay on one side, because CMF is more useful as confirmation than as a single-bar trigger.
   5. Divergence is important as well: if price rises while CMF weakens, upside participation may be thinning; if price falls while CMF improves, downside pressure may be losing commitment.
   6. CMF is most helpful for validating breakout quality and trend participation, and it is less reliable when volume data is distorted or when choppy ranges keep flipping the close location value."""

    def compute(self, df: pd.DataFrame) -> dict[str, pd.Series]:
        high, low, close, volume = (
            df[Column.HIGH],
            df[Column.LOW],
            df[Column.CLOSE],
            df[Column.VOLUME],
        )

        clv = ((close - low) - (high - close)) / (high - low)
        clv = clv.fillna(0.0)
        mf_volume = clv * volume
        volume_sum = volume.rolling(self.period).sum()
        cmf = mf_volume.rolling(self.period).sum() / volume_sum

        return {self.outputs[0]: cmf}
