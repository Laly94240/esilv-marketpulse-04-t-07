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


def make_raw_prices():
    idx = pd.to_datetime(
        ["2026-01-07", "2026-01-05", "2026-01-06", "2026-01-06", "2026-01-08", "2026-01-09"]
    )
    return pd.DataFrame(
        {
            "^GSPC": [103.0, 100.0, 101.0, 102.0, 104.0, 105.0],
            "MSFT": [203.0, 200.0, 201.0, 202.0, None, 205.0],
            "NVDA": [53.0, 50.0, 51.0, 52.0, 54.0, 0.0],
        },
        index=idx,
    )


def test_clean_prices_sorts_and_removes_duplicates():
    cleaned = data_loader.clean_prices(make_raw_prices())
    assert list(cleaned.index) == list(pd.to_datetime(["2026-01-05", "2026-01-06", "2026-01-07"]))
    assert cleaned["^GSPC"].tolist() == [100.0, 102.0, 103.0]


def test_clean_prices_drops_missing_and_non_positive():
    cleaned = data_loader.clean_prices(make_raw_prices())
    assert not cleaned.isna().any().any()
    assert (cleaned > 0).all().all()
    assert len(cleaned) == 3


def test_clean_prices_without_common_date_raises():
    prices = pd.DataFrame({"^GSPC": [1.0], "MSFT": [None]}, index=pd.to_datetime(["2026-01-05"]))
    with pytest.raises(ValueError):
        data_loader.clean_prices(prices)


def test_load_market_data_live(monkeypatch):
    monkeypatch.setattr(data_loader.yf, "Ticker", FakeTicker)
    prices = data_loader.load_market_data(["^GSPC", "MSFT", "NVDA"], "2026-01-01", "2026-02-01")
    assert prices.attrs["source"] == "live"
    assert list(prices.columns) == ["^GSPC", "MSFT", "NVDA"]


def test_load_market_data_falls_back_to_sample(monkeypatch):
    monkeypatch.setattr(data_loader.yf, "Ticker", EmptyTicker)
    prices = data_loader.load_market_data(["^GSPC", "MSFT", "NVDA"], "2026-01-01", "2026-02-01")
    assert prices.attrs["source"] == "sample"
    assert list(prices.columns) == ["^GSPC", "MSFT", "NVDA"]
    assert not prices.empty
    assert not prices.isna().any().any()


def test_load_sample_prices_unknown_ticker_raises():
    with pytest.raises(ValueError):
        data_loader.load_sample_prices(["AAPL"])
