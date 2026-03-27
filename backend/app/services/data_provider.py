from abc import ABC, abstractmethod
from datetime import date

import pandas as pd
import yfinance as yf
from binance.client import Client
from core.constants import TIMEZONE, KlineInterval


class DataProvider(ABC):
    @abstractmethod
    def fetch_ohlcv(
        self,
        symbol: str,
        interval: KlineInterval,
        start_date: date,
        end_date: date,
    ) -> pd.DataFrame:
        pass


class BinanceProvider(DataProvider):
    def __init__(self) -> None:
        self.client = Client()

    def fetch_ohlcv(
        self,
        symbol: str,
        interval: KlineInterval,
        start_date: date,
        end_date: date,
    ) -> pd.DataFrame:
        start_ms = int(pd.Timestamp(start_date, tz=TIMEZONE).timestamp() * 1000)
        end_ms = int(pd.Timestamp(end_date, tz=TIMEZONE).timestamp() * 1000)
        raw = self.client.get_historical_klines(
            symbol=symbol,
            interval=interval.binance_value,
            start_str=start_ms,
            end_str=end_ms,
        )
        df = pd.DataFrame(raw).iloc[:, :6]
        df.columns = ["datetime", "open", "high", "low", "close", "volume"]
        df["datetime"] = pd.to_datetime(
            df["datetime"], unit="ms", utc=True
        ).dt.tz_convert(TIMEZONE)
        for col in ["open", "high", "low", "close", "volume"]:
            df[col] = df[col].astype(float).round(2)
        return df


class YFinanceProvider(DataProvider):
    def fetch_ohlcv(
        self,
        symbol: str,
        interval: KlineInterval,
        start_date: date,
        end_date: date,
    ) -> pd.DataFrame:
        raw = yf.Ticker(symbol).history(
            interval=interval.yfinance_value, start=str(start_date), end=str(end_date)
        )
        df = raw.reset_index()[["Datetime", "Open", "High", "Low", "Close", "Volume"]]
        df.columns = ["datetime", "open", "high", "low", "close", "volume"]
        df["datetime"] = pd.to_datetime(df["datetime"], utc=True).dt.tz_convert(
            TIMEZONE
        )
        for col in ["open", "high", "low", "close", "volume"]:
            df[col] = df[col].astype(float).round(2)
        return df
