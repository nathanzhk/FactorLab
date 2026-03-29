import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class ForceIndicator(BaseIndicator):
    def __init__(self, period: int = 13):
        self.period = period
        self.outputs = (f"fi_{period}",)

    def description(self) -> str:
        return (
            f"Force Index (period={self.period}). "
            "Combines price change and volume to measure the force behind each "
            "price move. Positive values indicate buying pressure; negative values "
            "indicate selling pressure. EMA smoothing filters out noise. "
            "Divergence between Force Index and price warns of trend weakening. "
            "Use for confirming trend strength and spotting potential reversals."
        )

    def compute(self, df: pd.DataFrame) -> dict[str, pd.Series]:
        close, volume = df[Column.CLOSE], df[Column.VOLUME]

        raw = close.diff() * volume
        fi = raw.ewm(span=self.period, adjust=False).mean()

        return {self.outputs[0]: fi}
