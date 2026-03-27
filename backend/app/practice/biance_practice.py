from datetime import date

from core.constants import KlineInterval
from services import IndicatorPipeline
from services.data_providers import *
from services.indicators import *

provider = YFinanceProvider()
ohlcvs = provider.fetch_ohlcv(
    "NVDA", KlineInterval.HOUR_1, date(2026, 3, 25), date(2026, 3, 30)
)

print(ohlcvs)


pipeline = IndicatorPipeline(
    [
        MovingAverageIndicator(20),
        MovingAverageIndicator(60),
        RSIIndicator(14),
        RSIIndicator(21),
        MACDIndicator(),
    ]
)

df = pipeline.apply(ohlcvs)
print(df)