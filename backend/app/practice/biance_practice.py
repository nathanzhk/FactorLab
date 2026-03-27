from datetime import date

from core.constants import KlineInterval
from services.data_provider import BinanceProvider, YFinanceProvider

provider = YFinanceProvider()
ohlcvs = provider.fetch_ohlcv(
    "MSFT", KlineInterval.HOUR_1, date(2026, 2, 5), date(2026, 2, 6)
)

print(ohlcvs)
