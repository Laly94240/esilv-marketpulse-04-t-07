import pandas as pd


def calculate_period_return(prices: pd.DataFrame) -> pd.Series:
    """Calculate the total return over the period."""
    if prices.empty:
        raise ValueError("No price data available")

    return prices.iloc[-1] / prices.iloc[0] - 1


def calculate_cumulative_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """Calculate cumulative returns for each financial series."""
    if prices.empty:
        raise ValueError("No price data available")

    return prices / prices.iloc[0] - 1
