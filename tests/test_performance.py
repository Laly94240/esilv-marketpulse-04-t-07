import pandas as pd
import pytest

from src.analytics.performance import (
    calculate_cumulative_returns,
    calculate_period_return,
)


def test_calculate_period_return():
    prices = pd.DataFrame(
        {
            "MSFT": [100.0, 110.0, 120.0],
            "NVDA": [200.0, 190.0, 180.0],
            "^GSPC": [5000.0, 5100.0, 5250.0],
        }
    )

    expected = pd.Series({"MSFT": 0.20, "NVDA": -0.10, "^GSPC": 0.05})

    pd.testing.assert_series_equal(calculate_period_return(prices), expected)


def test_calculate_cumulative_returns():
    prices = pd.DataFrame(
        {
            "MSFT": [100.0, 110.0, 120.0],
            "NVDA": [200.0, 190.0, 180.0],
            "^GSPC": [5000.0, 5100.0, 5250.0],
        }
    )

    expected = pd.DataFrame(
        {
            "MSFT": [0.0, 0.10, 0.20],
            "NVDA": [0.0, -0.05, -0.10],
            "^GSPC": [0.0, 0.02, 0.05],
        }
    )

    pd.testing.assert_frame_equal(calculate_cumulative_returns(prices), expected)


def test_empty_prices():
    prices = pd.DataFrame()

    with pytest.raises(ValueError):
        calculate_period_return(prices)

    with pytest.raises(ValueError):
        calculate_cumulative_returns(prices)


def test_cumulative_returns_missing_data():
    prices = pd.DataFrame({"MSFT": [100.0, float("nan"), 120.0]})

    result = calculate_cumulative_returns(prices)

    assert result["MSFT"].iloc[0] == 0
    assert pd.isna(result["MSFT"].iloc[1])
    assert result["MSFT"].iloc[2] == pytest.approx(0.20)
