import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class DMAIndicator(BaseIndicator):

    def __init__(self, short_period: int = 10, long_period: int = 50):
        self.short_period = short_period
        self.long_period = long_period
        self.columns = ("dma", "dma_ama")

    def description(self) -> str:
        return (
            f"DMA (Difference of Moving Averages, "
            f"short={self.short_period}, long={self.long_period}). "
            "Calculates the difference between a short-term and long-term MA, "
            "plus its own moving average (AMA) as a signal line. "
            "DMA crossing above AMA is bullish; crossing below is bearish. "
            "Positive DMA indicates short-term strength over long-term trend. "
            "Use for identifying trend transitions and crossover signals."
        )

    def calculate(self, df: pd.DataFrame) -> pd.DataFrame:
        short_ma = df[Column.CLOSE].rolling(self.short_period).mean()
        long_ma = df[Column.CLOSE].rolling(self.long_period).mean()
        dma = short_ma - long_ma
        ama = dma.rolling(self.short_period).mean()

        return pd.DataFrame(
            {"dma": dma, "dma_ama": ama},
            index=df.index,
        )
