from datetime import date

import binance as ba
import pandas as pd
from core.constants import DATETIME, OHLCV, TIMEZONE, KlineInterval
from services.data_provider import DataProvider

COLS = [DATETIME] + OHLCV


class BinanceProvider(DataProvider):
    def __init__(self) -> None:
        self.client = ba.Client()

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
        df.columns = COLS
        df[DATETIME] = pd.to_datetime(
            df[DATETIME],
            unit="ms",
            utc=True,
        ).dt.tz_convert(TIMEZONE)
        for col in OHLCV:
            df[col] = df[col].astype(float).round(2)
        return df
