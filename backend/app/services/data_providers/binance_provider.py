from datetime import date

import pandas as pd
from binance import Client
from core.constants import TIMEZONE, Column, KlineInterval
from services.data_provider import ALL_COLUMNS, OHLCV_COLUMNS, DataProvider


class BinanceProvider(DataProvider):
    def __init__(self):
        self.client = Client()

    def fetch_ohlcv(
        self,
        symbol: str,
        interval: KlineInterval,
        start_date: date,
        end_date: date,
    ) -> pd.DataFrame:
        raw = self.client.get_historical_klines(
            symbol=symbol,
            interval=interval.binance_value,
            start_str=int(pd.Timestamp(start_date, tz=TIMEZONE).timestamp() * 1000),
            end_str=int(pd.Timestamp(end_date, tz=TIMEZONE).timestamp() * 1000),
        )
        df = pd.DataFrame(raw).iloc[:, :6]
        df.columns = ALL_COLUMNS
        df[Column.DATETIME] = pd.to_datetime(
            df[Column.DATETIME],
            unit="ms",
            utc=True,
        ).dt.tz_convert(TIMEZONE)
        for col in OHLCV_COLUMNS:
            df[col] = df[col].astype(float).round(2)
        return df
