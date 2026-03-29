import pytest
from services.indicators import (
    MovingAverageConvergenceDivergenceIndicator,
    RelativeStrengthIndicator,
    SimpleMovingAverageIndicator,
)


class TestSMAIndicatorDescription:
    def test_description_returns_string(self):
        indicator = SimpleMovingAverageIndicator(period=20)
        assert isinstance(indicator.description(), str)

    def test_description_includes_window(self):
        indicator = SimpleMovingAverageIndicator(period=20)
        assert "20" in indicator.description()

    def test_description_different_windows(self):
        ma50 = SimpleMovingAverageIndicator(period=50)
        assert "50" in ma50.description()


class TestRSIIndicatorDescription:
    def test_description_returns_string(self):
        indicator = RelativeStrengthIndicator(period=14)
        assert isinstance(indicator.description(), str)

    def test_description_includes_period(self):
        indicator = RelativeStrengthIndicator(period=14)
        assert "14" in indicator.description()

    def test_description_different_periods(self):
        indicator = RelativeStrengthIndicator(period=7)
        assert "7" in indicator.description()


class TestMACDIndicatorDescription:
    def test_description_returns_string(self):
        indicator = MovingAverageConvergenceDivergenceIndicator()
        assert isinstance(indicator.description(), str)

    def test_description_includes_ema_spans(self):
        indicator = MovingAverageConvergenceDivergenceIndicator()
        desc = indicator.description()
        assert "12" in desc
        assert "26" in desc

    def test_description_includes_signal_span(self):
        indicator = MovingAverageConvergenceDivergenceIndicator()
        assert "9" in indicator.description()
