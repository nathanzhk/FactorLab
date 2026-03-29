import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class SimpleMovingAverageIndicator(BaseIndicator):
    def __init__(self, period: int = 20):
        self.period = period
        self.outputs = (f"sma_{self.period}",)

    def description(self) -> str:
        return f"""1. Simple Moving Average (SMA), a basic trend-following average that smooths price by taking the arithmetic mean of the last N closes.

2. Params:
   Lookback period (period) Controls how many closes are averaged into the baseline; default {self.period}.

3. Inputs:
   Close price (close) Provides the price series being averaged.

4. Outputs:
   Simple moving average ({self.outputs[0]}) The rolling arithmetic mean of close prices.

5. Interpretation:
   1. Start with SMA as a slower trend baseline that smooths price noise.
   2. Bullish when price is above the SMA and the SMA is sloping upward, because recent closes are consistently lifting the average.
   3. Bearish when price is below the SMA and the SMA is sloping downward, because recent closes are consistently pulling the average lower.
   4. Crosses through the SMA can signal a regime shift, but they are more reliable when price can hold the new side of the average instead of immediately reversing.
   5. When multiple SMAs are used, a shorter SMA crossing above a longer SMA can confirm bullish trend improvement, while the opposite crossover can confirm bearish deterioration.
   6. SMA is slower and smoother than EMA, which makes it useful for structural trend analysis but also more lagging when the market turns quickly."""

    def compute(self, df: pd.DataFrame) -> dict[str, pd.Series]:
        close = df[Column.CLOSE]

        sma = close.rolling(self.period).mean()

        return {self.outputs[0]: sma}
