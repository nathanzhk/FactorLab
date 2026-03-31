import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class IchimokuCloudIndicator(BaseIndicator):
    def __init__(
        self,
        tenkan_period: int = 9,
        kijun_period: int = 26,
        senkou_b_period: int = 52,
    ):
        self.tenkan_period = tenkan_period
        self.kijun_period = kijun_period
        self.senkou_b_period = senkou_b_period
        self.outputs = (
            f"ic_tenkan_{tenkan_period}_{kijun_period}_{senkou_b_period}",
            f"ic_kijun_{tenkan_period}_{kijun_period}_{senkou_b_period}",
            f"ic_senkou_a_{tenkan_period}_{kijun_period}_{senkou_b_period}",
            f"ic_senkou_b_{tenkan_period}_{kijun_period}_{senkou_b_period}",
            f"ic_chikou_{tenkan_period}_{kijun_period}_{senkou_b_period}",
        )

    def compute(self, df: pd.DataFrame) -> dict[str, pd.Series]:
        high, low, close = df[Column.HIGH], df[Column.LOW], df[Column.CLOSE]

        tenkan = (
            high.rolling(self.tenkan_period).max()
            + low.rolling(self.tenkan_period).min()
        ) / 2

        kijun = (
            high.rolling(self.kijun_period).max() + low.rolling(self.kijun_period).min()
        ) / 2

        senkou_a = ((tenkan + kijun) / 2).shift(self.kijun_period)

        senkou_b = (
            (
                high.rolling(self.senkou_b_period).max()
                + low.rolling(self.senkou_b_period).min()
            )
            / 2
        ).shift(self.kijun_period)

        chikou = close.shift(-self.kijun_period)

        return {
            self.outputs[0]: tenkan,
            self.outputs[1]: kijun,
            self.outputs[2]: senkou_a,
            self.outputs[3]: senkou_b,
            self.outputs[4]: chikou,
        }

    def description(self) -> str:
        return f"""Ichimoku Cloud (Ichimoku Kinko Hyo, Ichimoku), a multi-part trend system that combines direction, momentum, and projected support or resistance in one framework.

1. Params:
   Conversion line period (tenkan_period) Controls the short-term equilibrium window for the Tenkan-sen; default {self.tenkan_period}.
   Base line period (kijun_period) Controls the medium-term equilibrium window for the Kijun-sen and the forward shift; default {self.kijun_period}.
   Leading span B period (senkou_b_period) Controls the long-term equilibrium window for Senkou Span B; default {self.senkou_b_period}.

2. Inputs:
   High price (high) Used to compute the rolling midpoints for Ichimoku lines.
   Low price (low) Used to compute the rolling midpoints for Ichimoku lines.
   Close price (close) Used for the Chikou span and as the main reference against the cloud.

3. Outputs:
   Conversion line ({self.outputs[0]}) The short-term equilibrium line, also known as Tenkan-sen.
   Base line ({self.outputs[1]}) The medium-term equilibrium line, also known as Kijun-sen.
   Leading span A ({self.outputs[2]}) The first forward-projected cloud boundary.
   Leading span B ({self.outputs[3]}) The second forward-projected cloud boundary.
   Lagging span ({self.outputs[4]}) The close shifted backward relative to the current bar, also known as Chikou span in chart interpretation.

4. Interpretation:
   1. Read Ichimoku in layers. Start with price versus the cloud to identify the broad regime.
   2. Bullish when price is above the cloud, because the market is trading above projected support; it becomes stronger when the cloud ahead is also bullish and the conversion line is above the base line.
   3. Bearish when price is below the cloud, because the market is trading below projected resistance; it becomes stronger when the cloud ahead is bearish and the conversion line is below the base line.
   4. If price is inside the cloud, the message is usually neutral or transitional, so crossovers and breakouts deserve less trust until price exits the cloud.
   5. Next compare the conversion line and base line: their crossover can signal momentum shifts, but cross quality improves when it agrees with the cloud regime rather than fighting it.
   6. Cloud thickness matters because a thicker cloud usually marks stronger projected support or resistance, while a thinner cloud is easier for price to penetrate.
   7. Ichimoku is powerful because it provides structure and confirmation together, but it is also information-dense, so the cleanest reads come from keeping the sequence consistent: cloud first, lines second, forward structure third."""
