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
            "ic_tenkan",
            "ic_kijun",
            "ic_senkou_a",
            "ic_senkou_b",
            "ic_chikou",
        )

    def description(self) -> str:
        return (
            f"Ichimoku Cloud (tenkan={self.tenkan_period}, kijun={self.kijun_period}, "
            f"senkou_b={self.senkou_b_period}). "
            "A comprehensive trend system providing support/resistance, trend "
            "direction, and momentum at a glance. Price above the cloud is bullish; "
            "below is bearish; inside is neutral. Tenkan-Kijun cross is a trade signal. "
            "Thick cloud indicates strong support/resistance. "
            "Use for multi-timeframe trend analysis with built-in confirmation."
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
