import pandas as pd
import pytest

from src.analytics.normalization import calculate_base_100


def test_calculate_base_100():
    prices = pd.DataFrame(
        {
            "MSFT": [100.0, 110.0, 120.0],
            "NVDA": [200.0, 190.0, 180.0],
            "^GSPC": [5000.0, 5100.0, 5250.0],
        }
    )

    expected = pd.DataFrame(
        {
            "MSFT": [100.0, 110.0, 120.0],
            "NVDA": [100.0, 95.0, 90.0],
            "^GSPC": [100.0, 102.0, 105.0],
        }
    )

    pd.testing.assert_frame_equal(calculate_base_100(prices), expected)


def test_base_100_empty_data():
    with pytest.raises(ValueError):
        calculate_base_100(pd.DataFrame())


@pytest.mark.parametrize("initial_price", [0.0, -100.0, float("nan")])
def test_base_100_invalid_initial_price(initial_price):
    prices = pd.DataFrame({"MSFT": [initial_price, 110.0]})

    with pytest.raises(ValueError):
        calculate_base_100(prices)


def test_base_100_missing_data():
    prices = pd.DataFrame({"MSFT": [200.0, float("nan"), 240.0]})

    result = calculate_base_100(prices)

    assert result["MSFT"].iloc[0] == 100
    assert pd.isna(result["MSFT"].iloc[1])
    assert result["MSFT"].iloc[2] == pytest.approx(120)
