from datetime import date

from core.constants import Interval
from services import IndicatorPipeline
from services.data_providers import *
from services.indicators import *

provider = YFinanceProvider()
ohlcvs = provider.fetch_ohlcv(
    "NVDA", Interval.HOUR_1, date(2026, 3, 25), date(2026, 3, 30)
)

print(ohlcvs)


pipeline = IndicatorPipeline(
    [
        SimpleMovingAverageIndicator(20),
        SimpleMovingAverageIndicator(60),
        RelativeStrengthIndicator(14),
        RelativeStrengthIndicator(21),
        MovingAverageConvergenceDivergenceIndicator(),
    ]
)

df = pipeline.apply(ohlcvs)
print(df)
