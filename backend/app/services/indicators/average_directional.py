import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class AverageDirectionalIndicator(BaseIndicator):
    def __init__(self, period: int = 14):
        self.period = period
        self.outputs = (f"adx_{period}", f"adx_plus_di_{period}", f"adx_minus_di_{period}")

    def compute(self, df: pd.DataFrame) -> dict[str, pd.Series]:
        high, low, close = df[Column.HIGH], df[Column.LOW], df[Column.CLOSE]

        plus_dm = high.diff()
        minus_dm = -low.diff()
        plus_mask = (plus_dm > minus_dm) & (plus_dm > 0)
        minus_mask = (minus_dm > plus_dm) & (minus_dm > 0)
        plus_dm = plus_dm.where(plus_mask, 0.0)
        minus_dm = minus_dm.where(minus_mask, 0.0)

        tr1 = high - low
        tr2 = (high - close.shift(1)).abs()
        tr3 = (low - close.shift(1)).abs()
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)

        alpha = 1 / self.period
        atr = tr.ewm(alpha=alpha, min_periods=self.period, adjust=False).mean()
        smooth_plus_dm = plus_dm.ewm(
            alpha=alpha, min_periods=self.period, adjust=False
        ).mean()
        smooth_minus_dm = minus_dm.ewm(
            alpha=alpha, min_periods=self.period, adjust=False
        ).mean()

        plus_di = 100 * smooth_plus_dm / atr
        minus_di = 100 * smooth_minus_dm / atr

        dx = 100 * (plus_di - minus_di).abs() / (plus_di + minus_di).replace(0, 1e-10)
        adx = dx.ewm(alpha=alpha, min_periods=self.period, adjust=False).mean()

        return {
            self.outputs[0]: adx,
            self.outputs[1]: plus_di,
            self.outputs[2]: minus_di,
        }

    def description(self) -> str:
        return f"""Average Directional Index (ADX), the trend-strength component of the Directional Movement system, used alongside the positive and negative directional indicators to separate strength from direction.

1. Params:
   Lookback period (period) Controls the smoothing window for directional movement and trend strength; default {self.period}.

2. Inputs:
   High price (high) Used to measure upward directional movement.
   Low price (low) Used to measure downward directional movement.
   Close price (close) Used in true-range calculations to capture gaps and volatility.

3. Outputs:
   Average Directional Index ({self.outputs[0]}) Measures trend strength on a non-directional scale that usually runs from 0 to 100.
   Positive Directional Indicator ({self.outputs[1]}) Measures the strength of bullish directional movement.
   Negative Directional Indicator ({self.outputs[2]}) Measures the strength of bearish directional movement.

4. Interpretation:
   1. Read ADX in two stages: first use +DI and -DI to identify direction, then use ADX to judge whether that directional signal is strong enough to matter.
   2. Bullish when +DI is above -DI, and it becomes more convincing when ADX is rising because the uptrend is strengthening rather than merely existing.
   3. Bearish when -DI is above +DI, and it becomes more convincing when ADX is rising because downside pressure is becoming more organized.
   4. ADX by itself does not tell you whether the market is bullish or bearish; it only tells you whether the current directional move has strength.
   5. As a practical threshold, ADX below roughly 20 often points to a ranging or weak-trend market, while readings above roughly 25 suggest trend-following signals deserve more respect.
   6. If ADX is falling after a strong reading, the trend may still be intact but momentum is no longer accelerating, so breakout entries become less attractive.
   7. Use ADX to decide whether to apply trend-following tools or mean-reversion tools; it is best as a market-condition filter rather than a standalone entry signal."""
