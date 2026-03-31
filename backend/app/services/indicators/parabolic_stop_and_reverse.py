import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class ParabolicStopAndReverseIndicator(BaseIndicator):
    def __init__(
        self, af_start: float = 0.02, af_step: float = 0.02, af_max: float = 0.2
    ):
        self.af_start = af_start
        self.af_step = af_step
        self.af_max = af_max
        self.outputs = (
            f"psar_{af_start}_{af_step}_{af_max}",
            f"psar_trend_{af_start}_{af_step}_{af_max}",
        )

    def compute(self, df: pd.DataFrame) -> dict[str, pd.Series]:
        high_series, low_series, close_series = (
            df[Column.HIGH],
            df[Column.LOW],
            df[Column.CLOSE],
        )

        high = high_series.values
        low = low_series.values
        close = close_series.values
        length = len(df)

        psar = close.copy()
        trend = [1] * length
        af = self.af_start
        ep = high[0]
        psar[0] = low[0]

        for i in range(1, length):
            prev_psar = psar[i - 1]
            prev_trend = trend[i - 1]

            if prev_trend == 1:
                psar[i] = prev_psar + af * (ep - prev_psar)
                psar[i] = min(psar[i], low[i - 1])
                if i >= 2:
                    psar[i] = min(psar[i], low[i - 2])

                if low[i] < psar[i]:
                    trend[i] = -1
                    psar[i] = ep
                    ep = low[i]
                    af = self.af_start
                else:
                    trend[i] = 1
                    if high[i] > ep:
                        ep = high[i]
                        af = min(af + self.af_step, self.af_max)
            else:
                psar[i] = prev_psar + af * (ep - prev_psar)
                psar[i] = max(psar[i], high[i - 1])
                if i >= 2:
                    psar[i] = max(psar[i], high[i - 2])

                if high[i] > psar[i]:
                    trend[i] = 1
                    psar[i] = ep
                    ep = high[i]
                    af = self.af_start
                else:
                    trend[i] = -1
                    if low[i] < ep:
                        ep = low[i]
                        af = min(af + self.af_step, self.af_max)

        psar_series = pd.Series(psar, index=df.index)
        trend_series = pd.Series(trend, index=df.index)

        return {self.outputs[0]: psar_series, self.outputs[1]: trend_series}

    def description(self) -> str:
        return f"""Parabolic Stop and Reverse (Parabolic SAR, PSAR, SAR), a trend-following stop-and-reverse indicator that places a dynamic reference point above or below price to track directional control.

1. Params:
   Initial acceleration factor (af_start) Sets the starting sensitivity of the SAR calculation after a new trend begins; default {self.af_start}.
   Acceleration step (af_step) Increases sensitivity as the trend extends and new extremes appear; default {self.af_step}.
   Maximum acceleration factor (af_max) Caps the SAR sensitivity so the stop does not accelerate without limit; default {self.af_max}.

2. Inputs:
   High price (high) Used to update the extreme point during upward phases.
   Low price (low) Used to update the extreme point during downward phases.
   Close price (close) Is currently loaded only as a working-series template in this implementation; the PSAR recursion itself is driven by highs and lows.

3. Outputs:
   Parabolic SAR value ({self.outputs[0]}) The dynamic stop level that trails below price in an uptrend and above price in a downtrend.
   PSAR trend state ({self.outputs[1]}) The direction flag, where 1 means uptrend and -1 means downtrend.

4. Interpretation:
   1. Start with the dot position: PSAR below price means uptrend, and above price means downtrend.
   2. Bullish when SAR remains below price and the trend state is 1, because the stop is trailing upward underneath the market and signaling ongoing upside control.
   3. Bearish when SAR remains above price and the trend state is -1, because the stop is trailing downward above the market and signaling ongoing downside control.
   4. The reversal signal comes when price crosses the SAR and the dots flip to the opposite side, which marks a stop-and-reverse event rather than just a small momentum wobble.
   5. As the trend extends, the acceleration factor makes SAR move closer to price, so the indicator becomes more protective and more sensitive over time.
   6. This makes PSAR useful for trailing stops and trend persistence, but also means sideways markets can produce repeated false flips and whipsaws.
   7. Use PSAR most confidently in clean directional markets and combine it with a trend-strength filter when the market is choppy."""
