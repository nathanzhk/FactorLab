import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class CommodityChannelIndicator(BaseIndicator):
    def __init__(self, period: int = 20):
        self.period = period
        self.outputs = (f"cci_{period}",)

    def description(self) -> str:
        return f"""1. Commodity Channel Index (CCI), a mean-deviation oscillator that shows how far typical price has moved away from its recent average.

2. Params:
   Lookback period (period) Controls the averaging window for typical price and mean deviation; default {self.period}.

3. Inputs:
   High price (high) Contributes to the typical price.
   Low price (low) Contributes to the typical price.
   Close price (close) Contributes to the typical price.

4. Outputs:
   Commodity Channel Index ({self.outputs[0]}) The standardized deviation of typical price from its rolling mean.

5. Interpretation:
   1. Start by treating CCI as a distance-from-average measure: the farther it moves from zero, the more stretched price is relative to its recent norm.
   2. Bullish when CCI crosses above zero and continues toward or above +100, because that shows price is moving above its average with enough force to indicate upside momentum.
   3. Bearish when CCI crosses below zero and continues toward or below -100, because that shows price is moving below its average with downside pressure.
   4. The +100 and -100 zones can mean either trend strength or overextension, so context matters: in a strong trend they may confirm momentum, while in a range they may warn of exhaustion.
   5. If CCI reverses back through zero after an extreme reading, that often marks a loss of directional control and can be an early sign of regime change.
   6. CCI can work in both ranging and trending markets, but it should be paired with a trend filter so you can separate continuation signals from reversal signals."""

    def compute(self, df: pd.DataFrame) -> dict[str, pd.Series]:
        high, low, close = df[Column.HIGH], df[Column.LOW], df[Column.CLOSE]

        typical_price = (high + low + close) / 3
        sma = typical_price.rolling(self.period).mean()
        mad = typical_price.rolling(self.period).apply(
            lambda x: (x - x.mean()).abs().mean(), raw=True
        )
        cci = (typical_price - sma) / (0.015 * mad)

        return {self.outputs[0]: cci}
