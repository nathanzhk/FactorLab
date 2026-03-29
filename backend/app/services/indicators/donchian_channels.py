import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class DonchianChannelsBandsIndicator(BaseIndicator):
    def __init__(self, period: int = 20):
        self.period = period
        self.outputs = (
            f"dc_upper_{period}",
            f"dc_middle_{period}",
            f"dc_lower_{period}",
        )

    def description(self) -> str:
        return f"""1. Donchian Channels (Donchian Channel), a breakout channel that tracks the highest high and lowest low over a rolling window.

2. Params:
   Lookback period (period) Controls how many periods define the breakout range; default {self.period}.

3. Inputs:
   High price (high) Used to compute the rolling channel high.
   Low price (low) Used to compute the rolling channel low.

4. Outputs:
   Upper channel ({self.outputs[0]}) The rolling highest high.
   Middle channel ({self.outputs[1]}) The midpoint between the upper and lower channels.
   Lower channel ({self.outputs[2]}) The rolling lowest low.

5. Interpretation:
   1. Start by treating the channel as the market's recent boundary: the upper line marks resistance from the recent window, and the lower line marks support from the same window.
   2. Bullish when price breaks and holds above the upper channel, because the market is exceeding its recent ceiling and signaling upside expansion.
   3. Bearish when price breaks and holds below the lower channel, because the market is falling through its recent floor and signaling downside expansion.
   4. If price remains inside the channel, the indicator is telling you that no fresh breakout has been confirmed yet, so directional conviction should be lower.
   5. The middle channel can help frame whether price is trading in the upper half or lower half of the recent range, but the primary signal comes from boundary breaks.
   6. Donchian Channels work best in breakout and trend-following systems, while choppy conditions can create false breakouts that need confirmation from volume or momentum."""

    def compute(self, df: pd.DataFrame) -> dict[str, pd.Series]:
        high, low = df[Column.HIGH], df[Column.LOW]

        upper = high.rolling(self.period).max()
        lower = low.rolling(self.period).min()
        middle = (upper + lower) / 2

        return {
            self.outputs[0]: upper,
            self.outputs[1]: middle,
            self.outputs[2]: lower,
        }
