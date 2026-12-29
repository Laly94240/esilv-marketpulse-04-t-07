import pandas as pd


def calculate_daily_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """Calculate daily returns for each financial series."""
    return prices.pct_change(fill_method=None)
