import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class BollingerBandsIndicator(BaseIndicator):
    def __init__(self, period: int = 20, num_std: float = 2.0):
        self.period = period
        self.num_std = num_std
        self.outputs = (
            f"bb_upper_{period}_{num_std}",
            f"bb_middle_{period}_{num_std}",
            f"bb_lower_{period}_{num_std}",
            f"bb_width_{period}_{num_std}",
        )

    def compute(self, df: pd.DataFrame) -> dict[str, pd.Series]:
        close = df[Column.CLOSE]

        middle = close.rolling(self.period).mean()
        std = close.rolling(self.period).std()
        upper = middle + self.num_std * std
        lower = middle - self.num_std * std
        width = (upper - lower) / middle

        return {
            self.outputs[0]: upper,
            self.outputs[1]: middle,
            self.outputs[2]: lower,
            self.outputs[3]: width,
        }

    def description(self) -> str:
        return f"""Bollinger Bands (BB, Bollinger Band), a volatility envelope built around a moving average to show relative price stretch, compression, and expansion.

1. Params:
   Lookback period (period) Controls the moving-average and standard-deviation window; default {self.period}.
   Standard deviation multiplier (num_std) Sets how far the outer bands sit from the middle band; default {self.num_std}.

2. Inputs:
   Close price (close) Drives the middle band, the rolling deviation, and the final band width.

3. Outputs:
   Upper band ({self.outputs[0]}) The upper volatility envelope above the middle band.
   Middle band ({self.outputs[1]}) The rolling mean that acts as the central reference line.
   Lower band ({self.outputs[2]}) The lower volatility envelope below the middle band.
   Band width ({self.outputs[3]}) The normalized distance between the upper and lower bands.

4. Interpretation:
   1. Begin by identifying the market regime: the bands describe whether price is stretched relative to its recent average and whether volatility is contracting or expanding.
   2. A bullish read can come from price reclaiming the middle band and then riding the upper half of the structure, because that suggests buyers are controlling the average and pushing volatility upward.
   3. A bearish read can come from price failing below the middle band and staying in the lower half of the structure, because that suggests sellers are controlling the average.
   4. Touches of the upper or lower band are not automatic reversal signals; in a strong trend, price can keep walking the band for longer than a mean-reversion trader expects.
   5. The clearest early warning comes from width: a narrow band width signals compression, and the eventual expansion often precedes a directional breakout that still needs confirmation from price behavior.
   6. In ranging markets, repeated rejection from the upper band and support near the lower band can support mean-reversion logic; in trending markets, the middle band often becomes the more useful dynamic support or resistance line.
   7. Use Bollinger Bands with trend filters or momentum confirmation so you do not confuse healthy trend expansion with overbought or oversold exhaustion."""
