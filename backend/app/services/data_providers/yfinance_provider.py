from datetime import date

import pandas as pd
from core.constants import DATETIME, OHLCV, TIMEZONE, KlineInterval
from services.data_provider import DataProvider
from yfinance import Ticker

COLS = [DATETIME] + OHLCV


class YFinanceProvider(DataProvider):
    def fetch_ohlcv(
        self,
        symbol: str,
        interval: KlineInterval,
        start_date: date,
        end_date: date,
    ) -> pd.DataFrame:
        raw = Ticker(symbol).history(
            interval=interval.yfinance_value,
            start=str(start_date),
            end=str(end_date),
        )
        df = raw.reset_index()[["Datetime", "Open", "High", "Low", "Close", "Volume"]]
        df.columns = COLS
        df[DATETIME] = pd.to_datetime(
            df[DATETIME],
            utc=True,
        ).dt.tz_convert(TIMEZONE)
        for col in OHLCV:
            df[col] = df[col].astype(float).round(2)
        return df
