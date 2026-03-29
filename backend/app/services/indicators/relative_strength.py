import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class RelativeStrengthIndicator(BaseIndicator):
    def __init__(self, period: int = 14):
        self.period = period
        self.outputs = (f"rsi_{period}",)

    def description(self) -> str:
        return f"""1. Relative Strength Index (RSI), a bounded momentum oscillator that compares average gains and losses to show whether price pressure is strengthening or weakening.

2. Params:
   Lookback period (period) Controls the smoothing window for average gains and losses; default {self.period}.

3. Inputs:
   Close price (close) Provides the period-to-period changes used to separate gains from losses.

4. Outputs:
   Relative Strength Index ({self.outputs[0]}) The oscillator that ranges from 0 to 100 and summarizes momentum balance.

5. Interpretation:
   1. Start with the 50 line: above 50 favors bulls, below 50 favors bears.
   2. A bullish read becomes clearer when RSI moves above 50 and continues rising, because upside momentum is broadening; strength is often considered stretched once RSI moves into the 70-plus zone.
   3. A bearish read becomes clearer when RSI moves below 50 and continues falling, because downside momentum is broadening; weakness is often considered stretched once RSI moves into the 30-below zone.
   4. The 70 and 30 levels are context tools, not automatic reversal rules: in strong trends RSI can stay elevated or depressed for an extended period.
   5. Divergence adds another layer: if price makes a new high without RSI confirming, upside momentum may be fading; if price makes a new low without RSI confirming, selling pressure may be exhausting.
   6. RSI is especially useful in ranging markets and for pullback analysis, but it needs trend context in strong directional markets so overbought is not mistaken for immediate bearishness."""

    def compute(self, df: pd.DataFrame) -> dict[str, pd.Series]:
        close = df[Column.CLOSE]

        delta = close.diff()
        gain = delta.clip(lower=0)
        loss = -delta.clip(upper=0)

        avg_gain = gain.ewm(
            alpha=1 / self.period, min_periods=self.period, adjust=False
        ).mean()
        avg_loss = loss.ewm(
            alpha=1 / self.period, min_periods=self.period, adjust=False
        ).mean()
        rsi = 100 - (100 / (1 + avg_gain / avg_loss))

        return {self.outputs[0]: rsi}
