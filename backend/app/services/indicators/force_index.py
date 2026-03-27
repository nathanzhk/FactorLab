import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class ForceIndexIndicator(BaseIndicator):

    def __init__(self, period: int = 13):
        self.period = period
        self.columns = (f"force_index_{period}",)

    def description(self) -> str:
        return (
            f"Force Index (period={self.period}). "
            "Combines price change and volume to measure the force behind each "
            "price move. Positive values indicate buying pressure; negative values "
            "indicate selling pressure. EMA smoothing filters out noise. "
            "Divergence between Force Index and price warns of trend weakening. "
            "Use for confirming trend strength and spotting potential reversals."
        )

    def calculate(self, df: pd.DataFrame) -> pd.Series:
        raw = df[Column.CLOSE].diff() * df[Column.VOLUME]
        return raw.ewm(span=self.period, adjust=False).mean()
