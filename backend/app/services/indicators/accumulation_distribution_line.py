import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class AccumulationDistributionIndicatorLine(BaseIndicator):
    outputs = ("adl",)

    def description(self) -> str:
        return (
            "ADL (Accumulation/Distribution Line). "
            "Cumulative indicator using the close location value (CLV) and volume "
            "to assess whether a stock is being accumulated (bought) or distributed "
            "(sold). Rising AD confirms an uptrend; falling AD confirms a downtrend. "
            "Divergence between AD and price signals potential reversal. "
            "Use to gauge institutional money flow behind price movements."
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
        adl = (clv * volume).cumsum()

        return {self.outputs[0]: adl}
