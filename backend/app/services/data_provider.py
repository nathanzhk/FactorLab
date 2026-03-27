from abc import ABC, abstractmethod
from datetime import date

import pandas as pd
from core.constants import Column, KlineInterval

OHLCV_COLUMNS = [Column.OPEN, Column.HIGH, Column.LOW, Column.CLOSE, Column.VOLUME]
ALL_COLUMNS = [Column.DATETIME] + OHLCV_COLUMNS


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
