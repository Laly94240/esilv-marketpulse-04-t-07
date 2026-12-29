import pandas as pd
import pytest

from src.analytics.relative import calculate_relative_performance


def test_relative_performance():
    prices = pd.DataFrame(
        {
            "MSFT": [100.0, 120.0],
            "NVDA": [200.0, 180.0],
            "^GSPC": [5000.0, 5250.0],
        }
    )

    expected = pd.Series({"MSFT": 0.15, "NVDA": -0.15})

    result = calculate_relative_performance(prices)

    pd.testing.assert_series_equal(result, expected)


def test_missing_benchmark():
    prices = pd.DataFrame({"MSFT": [100.0, 120.0]})

    with pytest.raises(ValueError):
        calculate_relative_performance(prices)


def test_relative_performance_missing_data():
    prices = pd.DataFrame(
        {
            "MSFT": [100.0, float("nan")],
            "NVDA": [200.0, 220.0],
            "^GSPC": [5000.0, 5250.0],
        }
    )

    result = calculate_relative_performance(prices)

    assert pd.isna(result["MSFT"])
    assert result["NVDA"] == pytest.approx(0.05)
