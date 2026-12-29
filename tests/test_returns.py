import pandas as pd

from src.analytics.returns import calculate_daily_returns


def test_calculate_daily_returns():
    prices = pd.DataFrame(
        {
            "MSFT": [100.0, 110.0, 121.0],
            "NVDA": [200.0, 190.0, 209.0],
            "^GSPC": [5000.0, 5100.0, 5049.0],
        }
    )

    expected = pd.DataFrame(
        {
            "MSFT": [float("nan"), 0.10, 0.10],
            "NVDA": [float("nan"), -0.05, 0.10],
            "^GSPC": [float("nan"), 0.02, -0.01],
        }
    )

    result = calculate_daily_returns(prices)

    pd.testing.assert_frame_equal(result, expected)


def test_daily_returns_missing_data():
    prices = pd.DataFrame({"MSFT": [100.0, float("nan"), 110.0, 121.0]})

    result = calculate_daily_returns(prices)

    assert result["MSFT"].iloc[:3].isna().all()
    assert abs(result["MSFT"].iloc[3] - 0.10) < 1e-10
