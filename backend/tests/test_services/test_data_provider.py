from datetime import date, datetime, timezone
from unittest.mock import MagicMock, patch

import pandas as pd
import pytest

from app.core.constants import KlineInterval
from app.services.data_provider import BinanceProvider, YFinanceProvider


class TestYFinanceProviderOutputFormat:
    """YFinanceProvider.fetch_ohlcv must return the same column schema as BinanceProvider."""

    def _make_yfinance_df(self) -> pd.DataFrame:
        """Build a DataFrame that mimics what yf.Ticker.history() returns."""
        index = pd.DatetimeIndex(
            [
                datetime(2025, 1, 1, 0, 0, tzinfo=timezone.utc),
                datetime(2025, 1, 2, 0, 0, tzinfo=timezone.utc),
            ],
            name="Datetime",
        )
        return pd.DataFrame(
            {
                "Open": [95000.0, 96000.0],
                "High": [96000.0, 97000.0],
                "Low": [94000.0, 95000.0],
                "Close": [95500.0, 96500.0],
                "Volume": [1200.5, 1500.0],
                "Dividends": [0.0, 0.0],
                "Stock Splits": [0.0, 0.0],
            },
            index=index,
        )

    @patch("app.services.data_provider.yf.Ticker")
    def test_returns_datetime_column(self, mock_ticker):
        mock_ticker.return_value.history.return_value = self._make_yfinance_df()
        provider = YFinanceProvider()
        df = provider.fetch_ohlcv("AAPL", KlineInterval.DAY_1, date(2025, 1, 1), date(2025, 1, 3))
        assert "datetime" in df.columns

    @patch("app.services.data_provider.yf.Ticker")
    def test_returns_ohlcv_columns_lowercase(self, mock_ticker):
        mock_ticker.return_value.history.return_value = self._make_yfinance_df()
        provider = YFinanceProvider()
        df = provider.fetch_ohlcv("AAPL", KlineInterval.DAY_1, date(2025, 1, 1), date(2025, 1, 3))
        assert list(df.columns) == ["datetime", "open", "high", "low", "close", "volume"]

    @patch("app.services.data_provider.yf.Ticker")
    def test_no_extra_columns(self, mock_ticker):
        mock_ticker.return_value.history.return_value = self._make_yfinance_df()
        provider = YFinanceProvider()
        df = provider.fetch_ohlcv("AAPL", KlineInterval.DAY_1, date(2025, 1, 1), date(2025, 1, 3))
        assert set(df.columns) == {"datetime", "open", "high", "low", "close", "volume"}

    @patch("app.services.data_provider.yf.Ticker")
    def test_datetime_is_est(self, mock_ticker):
        mock_ticker.return_value.history.return_value = self._make_yfinance_df()
        provider = YFinanceProvider()
        df = provider.fetch_ohlcv("AAPL", KlineInterval.DAY_1, date(2025, 1, 1), date(2025, 1, 3))
        assert str(df["datetime"].dt.tz) == "America/New_York"

    @patch("app.services.data_provider.yf.Ticker")
    def test_datetime_values_match_index(self, mock_ticker):
        raw = self._make_yfinance_df()
        mock_ticker.return_value.history.return_value = raw
        provider = YFinanceProvider()
        df = provider.fetch_ohlcv("AAPL", KlineInterval.DAY_1, date(2025, 1, 1), date(2025, 1, 3))
        expected = raw.index.to_list()
        assert df["datetime"].to_list() == expected

    @patch("app.services.data_provider.yf.Ticker")
    def test_ohlcv_values_are_float(self, mock_ticker):
        mock_ticker.return_value.history.return_value = self._make_yfinance_df()
        provider = YFinanceProvider()
        df = provider.fetch_ohlcv("AAPL", KlineInterval.DAY_1, date(2025, 1, 1), date(2025, 1, 3))
        for col in ["open", "high", "low", "close", "volume"]:
            assert df[col].dtype == float, f"{col} should be float"

    @patch("app.services.data_provider.yf.Ticker")
    def test_close_values_match_source(self, mock_ticker):
        mock_ticker.return_value.history.return_value = self._make_yfinance_df()
        provider = YFinanceProvider()
        df = provider.fetch_ohlcv("AAPL", KlineInterval.DAY_1, date(2025, 1, 1), date(2025, 1, 3))
        assert df["close"].to_list() == [95500.0, 96500.0]

    @patch("app.services.data_provider.yf.Ticker")
    def test_ohlcv_values_rounded_to_4_decimal_places(self, mock_ticker):
        raw = self._make_yfinance_df()
        # inject values with more than 4 decimal places
        raw["Open"] = [95000.123456, 96000.987654]
        raw["Close"] = [95500.111111, 96500.999999]
        mock_ticker.return_value.history.return_value = raw
        provider = YFinanceProvider()
        df = provider.fetch_ohlcv("AAPL", KlineInterval.DAY_1, date(2025, 1, 1), date(2025, 1, 3))
        assert df["open"].to_list() == [round(95000.123456, 4), round(96000.987654, 4)]
        assert df["close"].to_list() == [round(95500.111111, 4), round(96500.999999, 4)]


class TestBinanceProviderOutputFormat:
    """BinanceProvider.fetch_ohlcv must return exactly 6 columns, OHLCV rounded to 4 dp."""

    def _make_binance_raw(self) -> list:
        """Mimics the list-of-lists returned by client.get_historical_klines."""
        return [
            [
                1735689600000,   # open_time ms
                "95000.123456",  # open
                "96000.987654",  # high
                "94000.555555",  # low
                "95500.111111",  # close
                "1200.123456",   # volume
                1735693199999,   # close_time ms
                "114300000.0",   # quote_asset_volume
                1500,            # number_of_trades
                "600.0",         # taker_buy_base
                "57150000.0",    # taker_buy_quote
                "0",             # ignore
            ],
        ]

    def _provider_with_mock(self) -> tuple:
        mock_client = MagicMock()
        mock_client.get_historical_klines.return_value = self._make_binance_raw()
        provider = BinanceProvider()
        provider.client = mock_client
        return provider, mock_client

    def test_returns_exactly_6_columns(self):
        provider, _ = self._provider_with_mock()
        df = provider.fetch_ohlcv("BTCUSDT", KlineInterval.DAY_1, date(2025, 1, 1), date(2025, 1, 2))
        assert list(df.columns) == ["datetime", "open", "high", "low", "close", "volume"]

    def test_datetime_is_datetime_type(self):
        provider, _ = self._provider_with_mock()
        df = provider.fetch_ohlcv("BTCUSDT", KlineInterval.DAY_1, date(2025, 1, 1), date(2025, 1, 2))
        assert pd.api.types.is_datetime64_any_dtype(df["datetime"])

    def test_datetime_is_est(self):
        provider, _ = self._provider_with_mock()
        df = provider.fetch_ohlcv("BTCUSDT", KlineInterval.DAY_1, date(2025, 1, 1), date(2025, 1, 2))
        assert str(df["datetime"].dt.tz) == "America/New_York"

    def test_datetime_value_matches_raw_timestamp(self):
        provider, _ = self._provider_with_mock()
        df = provider.fetch_ohlcv("BTCUSDT", KlineInterval.DAY_1, date(2025, 1, 1), date(2025, 1, 2))
        expected = pd.to_datetime(1735689600000, unit="ms", utc=True).tz_convert("America/New_York")
        assert df["datetime"].iloc[0] == expected

    def test_ohlcv_values_rounded_to_4_decimal_places(self):
        provider, _ = self._provider_with_mock()
        df = provider.fetch_ohlcv("BTCUSDT", KlineInterval.DAY_1, date(2025, 1, 1), date(2025, 1, 2))
        assert df["open"].iloc[0] == round(95000.123456, 4)
        assert df["close"].iloc[0] == round(95500.111111, 4)
        assert df["volume"].iloc[0] == round(1200.123456, 4)
