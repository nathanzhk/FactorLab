import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class ExponentialMovingAverageIndicator(BaseIndicator):
    def __init__(self, period: int = 20):
        self.period = period
        self.outputs = (f"ema_{period}",)

    def description(self) -> str:
        return f"""1. Exponential Moving Average (EMA), a trend-following average that weights recent prices more heavily so it reacts faster than a simple moving average.

2. Params:
   Lookback period (period) Controls the smoothing horizon and responsiveness of the average; default {self.period}.

3. Inputs:
   Close price (close) Provides the price series being smoothed.

4. Outputs:
   Exponential moving average ({self.outputs[0]}) The smoothed price baseline with extra weight on recent closes.

5. Interpretation:
   1. Start with EMA as a fast trend baseline that stays closer to recent price than an SMA.
   2. Bullish when price is above the EMA and the EMA itself is sloping upward, because that means recent prices are consistently lifting the average.
   3. Bearish when price is below the EMA and the EMA is sloping downward, because recent prices are consistently dragging the average lower.
   4. Crosses through the EMA can signal regime shifts, but a single cross matters less than whether price can stay on the new side of the average.
   5. Shorter EMAs react faster and generate earlier signals with more noise, while longer EMAs react slower and provide cleaner but more lagging trend information.
   6. EMA works well in trending markets and as a pullback reference, but it becomes less reliable as a standalone signal when price is chopping back and forth around the line."""

    def compute(self, df: pd.DataFrame) -> dict[str, pd.Series]:
        close = df[Column.CLOSE]

        ema = close.ewm(span=self.period, adjust=False).mean()

        return {self.outputs[0]: ema}
