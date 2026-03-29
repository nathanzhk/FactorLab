import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class AverageDirectionalIndicator(BaseIndicator):
    def __init__(self, period: int = 14):
        self.period = period
        self.outputs = (f"adx_{period}", f"adx_plus_di_{period}", f"adx_minus_di_{period}")

    def description(self) -> str:
        return (
            f"ADX (Average Directional Index, period={self.period}). "
            "Measures trend strength on a 0-100 scale regardless of direction. "
            "ADX above 25 indicates a strong trend; below 20 indicates a weak or "
            "ranging market. +DI above -DI suggests bullish trend; -DI above +DI "
            "suggests bearish. Use to filter trending vs ranging conditions before "
            "applying trend-following or mean-reversion strategies."
        )

    def compute(self, df: pd.DataFrame) -> dict[str, pd.Series]:
        high, low, close = df[Column.HIGH], df[Column.LOW], df[Column.CLOSE]

        plus_dm = high.diff()
        minus_dm = -low.diff()
        plus_dm = plus_dm.where((plus_dm > minus_dm) & (plus_dm > 0), 0.0)
        minus_dm = minus_dm.where((minus_dm > plus_dm) & (minus_dm > 0), 0.0)

        tr1 = high - low
        tr2 = (high - close.shift(1)).abs()
        tr3 = (low - close.shift(1)).abs()
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)

        alpha = 1 / self.period
        atr = tr.ewm(alpha=alpha, min_periods=self.period, adjust=False).mean()
        smooth_plus_dm = plus_dm.ewm(
            alpha=alpha, min_periods=self.period, adjust=False
        ).mean()
        smooth_minus_dm = minus_dm.ewm(
            alpha=alpha, min_periods=self.period, adjust=False
        ).mean()

        plus_di = 100 * smooth_plus_dm / atr
        minus_di = 100 * smooth_minus_dm / atr

        dx = 100 * (plus_di - minus_di).abs() / (plus_di + minus_di)
        adx = dx.ewm(alpha=alpha, min_periods=self.period, adjust=False).mean()

        return {
            self.outputs[0]: adx,
            self.outputs[1]: plus_di,
            self.outputs[2]: minus_di,
        }
