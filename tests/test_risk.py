import numpy as np
import pandas as pd
import pytest

from src.analytics.risk import (
    calculate_annualized_volatility,
    calculate_correlation,
    calculate_max_drawdown,
    calculate_sharpe_ratio,
)


def test_annualized_volatility():
    prices = pd.DataFrame({"MSFT": [100.0, 110.0, 99.0]})

    expected = np.sqrt(0.02) * np.sqrt(252)

    result = calculate_annualized_volatility(prices)

    assert result["MSFT"] == pytest.approx(expected)


def test_sharpe_ratio():
    prices = pd.DataFrame({"MSFT": [100.0, 110.0, 110.0]})

    expected = (0.05 * 252) / (np.sqrt(0.005) * np.sqrt(252))

    result = calculate_sharpe_ratio(prices)

    assert result["MSFT"] == pytest.approx(expected)


def test_sharpe_zero_volatility():
    prices = pd.DataFrame({"MSFT": [100.0, 100.0, 100.0]})

    result = calculate_sharpe_ratio(prices)

    assert pd.isna(result["MSFT"])


def test_max_drawdown():
    prices = pd.DataFrame({"MSFT": [100.0, 120.0, 90.0, 110.0]})

    result = calculate_max_drawdown(prices)

    assert result["MSFT"] == pytest.approx(-0.25)


def test_correlation():
    prices = pd.DataFrame(
        {
            "MSFT": [100.0, 110.0, 99.0],
            "NVDA": [200.0, 220.0, 198.0],
            "^GSPC": [100.0, 90.0, 99.0],
        }
    )

    result = calculate_correlation(prices)

    assert result.loc["MSFT", "NVDA"] == pytest.approx(1.0)
    assert result.loc["MSFT", "^GSPC"] == pytest.approx(-1.0)


def test_volatility_missing_data():
    prices = pd.DataFrame({"MSFT": [100.0, float("nan"), 110.0]})

    result = calculate_annualized_volatility(prices)

    assert pd.isna(result["MSFT"])
