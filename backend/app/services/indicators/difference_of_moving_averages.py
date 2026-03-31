import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class DifferenceOfMovingAveragesIndicator(BaseIndicator):
    def __init__(self, short_period: int = 10, long_period: int = 50):
        self.short_period = short_period
        self.long_period = long_period
        self.outputs = (f"dma_{short_period}_{long_period}", f"dma_ama_{short_period}_{long_period}")

    def compute(self, df: pd.DataFrame) -> dict[str, pd.Series]:
        close = df[Column.CLOSE]

        short_ma = close.rolling(self.short_period).mean()
        long_ma = close.rolling(self.long_period).mean()
        dma = short_ma - long_ma
        ama = dma.rolling(self.short_period).mean()

        return {self.outputs[0]: dma, self.outputs[1]: ama}

    def description(self) -> str:
        return f"""Difference of Moving Averages (DMA), a trend-and-momentum indicator that compares a short moving average with a long moving average and then smooths the spread with a signal line.

1. Params:
   Short moving-average period (short_period) Controls the faster baseline that reacts to recent price changes; default {self.short_period}.
   Long moving-average period (long_period) Controls the slower baseline that represents the broader trend; default {self.long_period}.

2. Inputs:
   Close price (close) Used to compute both moving averages and their spread.

3. Outputs:
   Difference of moving averages ({self.outputs[0]}) The spread between the short moving average and the long moving average.
   Average of DMA ({self.outputs[1]}) The smoothed signal line derived from DMA.

4. Interpretation:
   1. Read DMA in sequence: first check whether the spread is above or below zero, then check how it behaves relative to its signal line.
   2. Bullish when DMA is above zero, because the short average is above the long average, and it becomes stronger when DMA also crosses above its signal line.
   3. Bearish when DMA is below zero, because the short average is below the long average, and it becomes stronger when DMA also crosses below its signal line.
   4. Crossovers between DMA and its signal line can act as early momentum shifts, while the zero line gives the broader directional bias.
   5. If DMA stays positive but starts shrinking, the uptrend may still exist even though momentum is fading; the same logic applies in reverse on the downside.
   6. DMA is best suited to trend-transition analysis and should be used carefully in sideways markets, where repeated crossovers can become noisy."""
