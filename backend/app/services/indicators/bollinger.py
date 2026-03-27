import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class BollingerBandsIndicator(BaseIndicator):

    def __init__(self, period: int = 20, num_std: float = 2.0):
        self.period = period
        self.num_std = num_std
        self.columns = ("bb_upper", "bb_middle", "bb_lower", "bb_width")

    def description(self) -> str:
        return (
            f"Bollinger Bands (period={self.period}, std={self.num_std}). "
            "Volatility envelope around a moving average. Price touching the "
            "upper band suggests overbought; touching lower band suggests oversold. "
            "Band squeeze (narrowing width) often precedes a breakout. "
            "Use for mean-reversion strategies in ranging markets or breakout "
            "detection when bands contract sharply."
        )

    def calculate(self, df: pd.DataFrame) -> pd.DataFrame:
        middle = df[Column.CLOSE].rolling(self.period).mean()
        std = df[Column.CLOSE].rolling(self.period).std()
        upper = middle + self.num_std * std
        lower = middle - self.num_std * std
        width = (upper - lower) / middle

        return pd.DataFrame(
            {
                "bb_upper": upper,
                "bb_middle": middle,
                "bb_lower": lower,
                "bb_width": width,
            },
            index=df.index,
        )
