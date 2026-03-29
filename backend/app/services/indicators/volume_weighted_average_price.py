import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class VolumeWeightedAveragePriceIndicator(BaseIndicator):
    outputs = ("vwap",)

    def description(self) -> str:
        return (
            "VWAP (Volume-Weighted Average Price). "
            "Calculates the average price weighted by volume, representing the "
            "true average price institutional traders have paid. Price above VWAP "
            "suggests bullish intraday sentiment; below suggests bearish. "
            "Commonly used as an intraday benchmark for execution quality. "
            "Ideal for day trading and assessing whether fills are favorable."
        )

    def compute(self, df: pd.DataFrame) -> dict[str, pd.Series]:
        high, low, close, volume = (
            df[Column.HIGH],
            df[Column.LOW],
            df[Column.CLOSE],
            df[Column.VOLUME],
        )

        typical_price = (high + low + close) / 3
        cum_tp_vol = (typical_price * volume).cumsum()
        cum_vol = volume.cumsum()
        vwap = cum_tp_vol / cum_vol

        return {self.outputs[0]: vwap}
