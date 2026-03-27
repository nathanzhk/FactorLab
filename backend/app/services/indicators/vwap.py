import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class VWAPIndicator(BaseIndicator):
    columns = ("vwap",)

    def description(self) -> str:
        return (
            "VWAP (Volume-Weighted Average Price). "
            "Calculates the average price weighted by volume, representing the "
            "true average price institutional traders have paid. Price above VWAP "
            "suggests bullish intraday sentiment; below suggests bearish. "
            "Commonly used as an intraday benchmark for execution quality. "
            "Ideal for day trading and assessing whether fills are favorable."
        )

    def calculate(self, df: pd.DataFrame) -> pd.Series:
        typical_price = (df[Column.HIGH] + df[Column.LOW] + df[Column.CLOSE]) / 3
        cum_tp_vol = (typical_price * df[Column.VOLUME]).cumsum()
        cum_vol = df[Column.VOLUME].cumsum()
        return cum_tp_vol / cum_vol
