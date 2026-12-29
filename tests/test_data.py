import pandas as pd
import pytest

from src.data import data_loader


class FakeTicker:
    def __init__(self, ticker):
        self.ticker = ticker

    def history(self, start, end, auto_adjust):
        idx = pd.date_range("2026-01-05", periods=3, freq="B", tz="America/New_York")
        return pd.DataFrame({"Close": [1.0, 2.0, 3.0]}, index=idx)


class EmptyTicker(FakeTicker):
    def history(self, start, end, auto_adjust):
        return pd.DataFrame()


def test_download_prices_one_column_per_ticker(monkeypatch):
    monkeypatch.setattr(data_loader.yf, "Ticker", FakeTicker)
    prices = data_loader.download_prices(["^GSPC", "MSFT", "NVDA"], "2026-01-01", "2026-02-01")
    assert list(prices.columns) == ["^GSPC", "MSFT", "NVDA"]
    assert prices.index.tz is None
    assert prices.index.is_monotonic_increasing


def test_download_prices_empty_raises(monkeypatch):
    monkeypatch.setattr(data_loader.yf, "Ticker", EmptyTicker)
    with pytest.raises(ValueError):
        data_loader.download_prices(["MSFT"], "2026-01-01", "2026-02-01")
