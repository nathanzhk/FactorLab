from datetime import date, datetime, timezone

import pytest
from pydantic import ValidationError

from app.models.market_data import OHLCVBar, OHLCVRequest, OHLCVResponse


class TestOHLCVRequest:
    def test_valid_request(self):
        req = OHLCVRequest(
            symbol="BTCUSDT",
            timeframe="1h",
            start_date=date(2025, 1, 1),
            end_date=date(2025, 2, 1),
        )
        assert req.symbol == "BTCUSDT"
        assert req.timeframe == "1h"
        assert req.start_date == date(2025, 1, 1)
        assert req.end_date == date(2025, 2, 1)
        assert req.limit is None

    def test_valid_request_with_limit(self):
        req = OHLCVRequest(
            symbol="ETHUSDT",
            timeframe="4h",
            start_date=date(2025, 1, 1),
            end_date=date(2025, 3, 1),
            limit=100,
        )
        assert req.limit == 100

    def test_missing_symbol_rejected(self):
        with pytest.raises(ValidationError):
            OHLCVRequest(
                timeframe="1h",
                start_date=date(2025, 1, 1),
                end_date=date(2025, 2, 1),
            )

    def test_missing_timeframe_rejected(self):
        with pytest.raises(ValidationError):
            OHLCVRequest(
                symbol="BTCUSDT",
                start_date=date(2025, 1, 1),
                end_date=date(2025, 2, 1),
            )

    def test_missing_start_date_rejected(self):
        with pytest.raises(ValidationError):
            OHLCVRequest(
                symbol="BTCUSDT",
                timeframe="1h",
                end_date=date(2025, 2, 1),
            )

    def test_missing_end_date_rejected(self):
        with pytest.raises(ValidationError):
            OHLCVRequest(
                symbol="BTCUSDT",
                timeframe="1h",
                start_date=date(2025, 1, 1),
            )


class TestOHLCVResponse:
    def test_valid_response(self):
        bars = [
            OHLCVBar(
                timestamp=datetime(2025, 1, 1, 0, 0, tzinfo=timezone.utc),
                open=95000.0,
                high=96000.0,
                low=94000.0,
                close=95500.0,
                volume=1200.5,
            )
        ]
        resp = OHLCVResponse(symbol="BTCUSDT", timeframe="1h", bars=bars)
        assert resp.symbol == "BTCUSDT"
        assert resp.timeframe == "1h"
        assert len(resp.bars) == 1
        assert resp.bars[0].close == 95500.0

    def test_empty_bars_allowed(self):
        resp = OHLCVResponse(symbol="BTCUSDT", timeframe="1h", bars=[])
        assert resp.bars == []

    def test_missing_symbol_rejected(self):
        with pytest.raises(ValidationError):
            OHLCVResponse(timeframe="1h", bars=[])

    def test_missing_timeframe_rejected(self):
        with pytest.raises(ValidationError):
            OHLCVResponse(symbol="BTCUSDT", bars=[])
