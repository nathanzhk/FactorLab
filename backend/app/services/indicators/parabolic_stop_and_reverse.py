import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class ParabolicStopAndReverseIndicator(BaseIndicator):
    outputs = ("psar", "psar_trend")

    def __init__(
        self, af_start: float = 0.02, af_step: float = 0.02, af_max: float = 0.2
    ):
        self.af_start = af_start
        self.af_step = af_step
        self.af_max = af_max

    def description(self) -> str:
        return (
            f"Parabolic SAR (AF start={self.af_start}, step={self.af_step}, "
            f"max={self.af_max}). "
            "A trend-following stop-and-reverse indicator. SAR dots below price "
            "indicate an uptrend; dots above indicate a downtrend. When price "
            "crosses the SAR, the trend reverses. Use for setting trailing stops "
            "and determining trend direction. Works best in strongly trending "
            "markets; produces whipsaws in sideways conditions."
        )

    def compute(self, df: pd.DataFrame) -> dict[str, pd.Series]:
        high_series, low_series, close_series = (
            df[Column.HIGH],
            df[Column.LOW],
            df[Column.CLOSE],
        )

        high = high_series.values
        low = low_series.values
        close = close_series.values
        length = len(df)

        psar = close.copy()
        trend = [1] * length
        af = self.af_start
        ep = high[0]
        psar[0] = low[0]

        for i in range(1, length):
            prev_psar = psar[i - 1]
            prev_trend = trend[i - 1]

            if prev_trend == 1:
                psar[i] = prev_psar + af * (ep - prev_psar)
                psar[i] = min(psar[i], low[i - 1])
                if i >= 2:
                    psar[i] = min(psar[i], low[i - 2])

                if low[i] < psar[i]:
                    trend[i] = -1
                    psar[i] = ep
                    ep = low[i]
                    af = self.af_start
                else:
                    trend[i] = 1
                    if high[i] > ep:
                        ep = high[i]
                        af = min(af + self.af_step, self.af_max)
            else:
                psar[i] = prev_psar + af * (ep - prev_psar)
                psar[i] = max(psar[i], high[i - 1])
                if i >= 2:
                    psar[i] = max(psar[i], high[i - 2])

                if high[i] > psar[i]:
                    trend[i] = 1
                    psar[i] = ep
                    ep = high[i]
                    af = self.af_start
                else:
                    trend[i] = -1
                    if low[i] < ep:
                        ep = low[i]
                        af = min(af + self.af_step, self.af_max)

        psar_series = pd.Series(psar, index=df.index)
        trend_series = pd.Series(trend, index=df.index)

        return {self.outputs[0]: psar_series, self.outputs[1]: trend_series}
