import pytest
from services.indicators import MovingAverageIndicator, RSIIndicator, MACDIndicator


class TestMovingAverageIndicatorDescription:
    def test_description_returns_string(self):
        indicator = MovingAverageIndicator(window=20)
        assert isinstance(indicator.description(), str)

    def test_description_includes_window(self):
        indicator = MovingAverageIndicator(window=20)
        assert "20" in indicator.description()

    def test_description_different_windows(self):
        ma50 = MovingAverageIndicator(window=50)
        assert "50" in ma50.description()


class TestRSIIndicatorDescription:
    def test_description_returns_string(self):
        indicator = RSIIndicator(period=14)
        assert isinstance(indicator.description(), str)

    def test_description_includes_period(self):
        indicator = RSIIndicator(period=14)
        assert "14" in indicator.description()

    def test_description_different_periods(self):
        indicator = RSIIndicator(period=7)
        assert "7" in indicator.description()


class TestMACDIndicatorDescription:
    def test_description_returns_string(self):
        indicator = MACDIndicator()
        assert isinstance(indicator.description(), str)

    def test_description_includes_ema_spans(self):
        indicator = MACDIndicator()
        desc = indicator.description()
        assert "12" in desc
        assert "26" in desc

    def test_description_includes_signal_span(self):
        indicator = MACDIndicator()
        assert "9" in indicator.description()
