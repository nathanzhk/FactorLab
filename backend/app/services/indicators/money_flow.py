import pandas as pd
from core.constants import Column
from services.indicator import BaseIndicator


class MoneyFlowIndicator(BaseIndicator):
    def __init__(self, period: int = 14):
        self.period = period
        self.outputs = (f"mfi_{period}",)

    def compute(self, df: pd.DataFrame) -> dict[str, pd.Series]:
        high, low, close, volume = (
            df[Column.HIGH],
            df[Column.LOW],
            df[Column.CLOSE],
            df[Column.VOLUME],
        )

        typical_price = (high + low + close) / 3
        raw_money_flow = typical_price * volume

        positive_flow = raw_money_flow.where(
            typical_price > typical_price.shift(1), 0.0
        )
        negative_flow = raw_money_flow.where(
            typical_price < typical_price.shift(1), 0.0
        )

        positive_sum = positive_flow.rolling(self.period).sum()
        negative_sum = negative_flow.rolling(self.period).sum()

        money_flow_ratio = positive_sum / negative_sum.replace(0, 1e-10)
        mfi = 100 - (100 / (1 + money_flow_ratio))

        return {self.outputs[0]: mfi}

    def description(self) -> str:
        return f"""Money Flow Index (MFI), a volume-weighted momentum oscillator that tracks whether money is flowing into or out of an asset.

1. Params:
   Lookback period (period) Controls the rolling window for positive and negative money flow; default {self.period}.

2. Inputs:
   High price (high) Contributes to the typical price used in money flow.
   Low price (low) Contributes to the typical price used in money flow.
   Close price (close) Contributes to the typical price used in money flow.
   Volume (volume) Weights price by participation to form raw money flow.

3. Outputs:
   Money Flow Index ({self.outputs[0]}) The bounded oscillator that compares positive money flow with negative money flow.

4. Interpretation:
   1. Read MFI as a momentum oscillator first: it shows whether buying or selling pressure is dominating after volume is taken into account.
   2. Bullish when MFI rises through the mid-zone and is especially notable when it recovers from low readings, because that suggests money flow is turning back toward buyers.
   3. Bearish when MFI falls through the mid-zone and is especially notable when it rolls over from high readings, because that suggests sellers are regaining control.
   4. Extreme zones help with context: readings above about 80 can mark strong upside pressure or overbought conditions, while readings below about 20 can mark strong downside pressure or oversold conditions.
   5. Those extremes should not be read mechanically; in a strong trend they can persist, while in a range they are more likely to precede reversal attempts.
   6. Divergence between price and MFI can warn of weakening trend quality, especially when price makes a fresh extreme that MFI does not confirm.
   7. MFI is most useful when you want an RSI-like read that also respects volume, and it works best when combined with trend context rather than used alone."""
