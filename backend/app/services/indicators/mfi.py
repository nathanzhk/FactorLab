import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class MFIIndicator(BaseIndicator):

    def __init__(self, period: int = 14):
        self.period = period
        self.columns = (f"mfi_{period}",)

    def description(self) -> str:
        return (
            f"MFI (Money Flow Index, period={self.period}). "
            "Volume-weighted RSI that combines price and volume to measure "
            "buying and selling pressure. Above 80 indicates overbought; "
            "below 20 indicates oversold. Divergence between MFI and price "
            "can signal reversals. More reliable than RSI alone because it "
            "incorporates volume. Use for confirming trends and spotting "
            "exhaustion in both trending and ranging markets."
        )

    def calculate(self, df: pd.DataFrame) -> pd.Series:
        typical_price = (df[Column.HIGH] + df[Column.LOW] + df[Column.CLOSE]) / 3
        raw_money_flow = typical_price * df[Column.VOLUME]

        positive_flow = raw_money_flow.where(typical_price > typical_price.shift(1), 0.0)
        negative_flow = raw_money_flow.where(typical_price < typical_price.shift(1), 0.0)

        positive_sum = positive_flow.rolling(self.period).sum()
        negative_sum = negative_flow.rolling(self.period).sum()

        money_flow_ratio = positive_sum / negative_sum
        return 100 - (100 / (1 + money_flow_ratio))
