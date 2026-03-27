import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class AccumulationDistributionIndicator(BaseIndicator):
    columns = ("ad",)

    def description(self) -> str:
        return (
            "AD (Accumulation/Distribution Line). "
            "Cumulative indicator using the close location value (CLV) and volume "
            "to assess whether a stock is being accumulated (bought) or distributed "
            "(sold). Rising AD confirms an uptrend; falling AD confirms a downtrend. "
            "Divergence between AD and price signals potential reversal. "
            "Use to gauge institutional money flow behind price movements."
        )

    def calculate(self, df: pd.DataFrame) -> pd.Series:
        high, low, close = df[Column.HIGH], df[Column.LOW], df[Column.CLOSE]
        clv = ((close - low) - (high - close)) / (high - low)
        clv = clv.fillna(0.0)
        return (clv * df[Column.VOLUME]).cumsum()
