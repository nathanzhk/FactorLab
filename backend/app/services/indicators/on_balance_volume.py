import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class OnBalanceVolumeIndicator(BaseIndicator):
    outputs = ("obv",)

    def description(self) -> str:
        return (
            "OBV (On-Balance Volume). "
            "Cumulative volume indicator that adds volume on up days and subtracts "
            "on down days. Rising OBV confirms an uptrend; falling OBV confirms a "
            "downtrend. Divergence between OBV and price often precedes reversals "
            "(e.g., price rising but OBV falling suggests weakening buying pressure). "
            "Use to validate price trends with volume confirmation."
        )

    def compute(self, df: pd.DataFrame) -> dict[str, pd.Series]:
        close, volume = df[Column.CLOSE], df[Column.VOLUME]

        direction = close.diff().apply(lambda x: 1 if x > 0 else (-1 if x < 0 else 0))
        obv = (direction * volume).cumsum()

        return {self.outputs[0]: obv}
