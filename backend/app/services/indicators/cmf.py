import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class CMFIndicator(BaseIndicator):

    def __init__(self, period: int = 20):
        self.period = period
        self.columns = (f"cmf_{period}",)

    def description(self) -> str:
        return (
            f"CMF (Chaikin Money Flow, period={self.period}). "
            "Measures the volume-weighted accumulation/distribution over N periods. "
            "Ranges from -1 to +1. Positive CMF indicates buying pressure "
            "(accumulation); negative indicates selling pressure (distribution). "
            "Sustained CMF above zero confirms bullish trend; below zero confirms "
            "bearish. Use to assess institutional money flow direction and "
            "validate breakout signals with volume confirmation."
        )

    def calculate(self, df: pd.DataFrame) -> pd.Series:
        high, low, close = df[Column.HIGH], df[Column.LOW], df[Column.CLOSE]
        clv = ((close - low) - (high - close)) / (high - low)
        clv = clv.fillna(0.0)
        mf_volume = clv * df[Column.VOLUME]
        return mf_volume.rolling(self.period).sum() / df[Column.VOLUME].rolling(self.period).sum()
