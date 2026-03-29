import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class AverageTrueRangeIndicator(BaseIndicator):
    def __init__(self, period: int = 14):
        self.period = period
        self.outputs = (f"atr_{period}",)

    def description(self) -> str:
        return f"""1. Average True Range (ATR), a volatility indicator that measures how much price is moving, without telling you which direction is winning.

2. Params:
   Lookback period (period) Controls how many periods are used to smooth true range; default {self.period}.

3. Inputs:
   High price (high) Defines the top of the period's range.
   Low price (low) Defines the bottom of the period's range.
   Close price (close) Provides the previous-close reference needed to capture gaps.

4. Outputs:
   Average True Range ({self.outputs[0]}) The smoothed true-range series that summarizes recent volatility.

5. Interpretation:
   1. Start with the core idea: ATR measures movement size, not direction, so it should be read as a volatility tool before it is used in any bullish or bearish context.
   2. A rising ATR means the market is expanding and price swings are becoming larger, which often happens during strong breakouts, climactic selloffs, or volatile reversals.
   3. A falling ATR means the market is calming down and price swings are shrinking, which is common during consolidations or mature trends that are losing energy.
   4. ATR does not produce a direct bullish signal or bearish signal on its own; instead, it tells you how much room price may need and how aggressive risk management should be.
   5. In a bullish setup, a higher ATR can confirm that an upside breakout has real expansion behind it, but it can also require wider stops and smaller position size.
   6. In a bearish setup, the same logic applies: rising ATR can confirm downside urgency, while falling ATR can imply the selloff is stabilizing.
   7. Use ATR for stop placement, trailing-stop distance, and position sizing, and combine it with directional indicators when you need an actual long or short bias."""

    def compute(self, df: pd.DataFrame) -> dict[str, pd.Series]:
        high, low, close = df[Column.HIGH], df[Column.LOW], df[Column.CLOSE]

        tr1 = high - low
        tr2 = (high - close.shift(1)).abs()
        tr3 = (low - close.shift(1)).abs()
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.ewm(
            alpha=1 / self.period, min_periods=self.period, adjust=False
        ).mean()

        return {self.outputs[0]: atr}
