import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class ChaikinMoneyFlowIndicator(BaseIndicator):
    def __init__(self, period: int = 20):
        self.period = period
        self.outputs = (f"cmf_{period}",)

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

    def compute(self, df: pd.DataFrame) -> dict[str, pd.Series]:
        high, low, close, volume = (
            df[Column.HIGH],
            df[Column.LOW],
            df[Column.CLOSE],
            df[Column.VOLUME],
        )

        clv = ((close - low) - (high - close)) / (high - low)
        clv = clv.fillna(0.0)
        mf_volume = clv * volume
        volume_sum = volume.rolling(self.period).sum()
        cmf = mf_volume.rolling(self.period).sum() / volume_sum

        return {self.outputs[0]: cmf}
