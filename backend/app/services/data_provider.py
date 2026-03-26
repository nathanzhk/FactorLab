from abc import ABC, abstractmethod
from datetime import date

import pandas as pd


class DataProvider(ABC):
    @abstractmethod
    async def fetch_ohlcv(
        self,
        symbol: str,
        timeframe: str,
        start_date: date,
        end_date: date,
    ) -> pd.DataFrame:
        """Fetch OHLCV data for a symbol and timeframe.

        Returns a DataFrame with columns: timestamp, open, high, low, close, volume.
        """
        ...


class BinanceProvider(DataProvider):
    async def fetch_ohlcv(
        self,
        symbol: str,
        timeframe: str,
        start_date: date,
        end_date: date,
    ) -> pd.DataFrame:
        raise NotImplementedError("Binance provider not yet implemented")


class YFinanceProvider(DataProvider):
    async def fetch_ohlcv(
        self,
        symbol: str,
        timeframe: str,
        start_date: date,
        end_date: date,
    ) -> pd.DataFrame:
        raise NotImplementedError("YFinance provider not yet implemented")
