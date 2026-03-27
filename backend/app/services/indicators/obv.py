import numpy as np
import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class OBVIndicator(BaseIndicator):
    columns = ("obv",)

    def description(self) -> str:
        return (
            "OBV (On-Balance Volume). "
            "Cumulative volume indicator that adds volume on up days and subtracts "
            "on down days. Rising OBV confirms an uptrend; falling OBV confirms a "
            "downtrend. Divergence between OBV and price often precedes reversals "
            "(e.g., price rising but OBV falling suggests weakening buying pressure). "
            "Use to validate price trends with volume confirmation."
        )

    def calculate(self, df: pd.DataFrame) -> pd.Series:
        direction = np.sign(df[Column.CLOSE].diff())
        return (direction * df[Column.VOLUME]).cumsum()
