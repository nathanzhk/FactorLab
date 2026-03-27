import pandas as pd
from services.indicator import BaseIndicator


class MovingAverageIndicator(BaseIndicator):
    required_columns = ("close",)

    def __init__(self, window: int):
        self.window = window
        self.output_columns = (f"ma{window}",)

    def calculate(self, df: pd.DataFrame) -> pd.Series:
        return df["close"].rolling(self.window).mean()