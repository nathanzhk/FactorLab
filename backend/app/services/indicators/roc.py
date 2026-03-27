import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class ROCIndicator(BaseIndicator):

    def __init__(self, period: int = 12):
        self.period = period
        self.columns = (f"roc_{period}",)

    def description(self) -> str:
        return (
            f"ROC (Rate of Change, period={self.period}). "
            "Measures the percentage change in price over N periods. "
            "Positive ROC indicates upward momentum; negative indicates downward. "
            "Zero-line crossovers signal trend changes. Extreme readings may "
            "indicate overbought/oversold conditions. "
            "Use for momentum confirmation and divergence detection."
        )

    def calculate(self, df: pd.DataFrame) -> pd.Series:
        close = df[Column.CLOSE]
        return 100 * (close - close.shift(self.period)) / close.shift(self.period)
