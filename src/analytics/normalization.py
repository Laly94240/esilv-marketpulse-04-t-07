import pandas as pd


def calculate_base_100(prices: pd.DataFrame) -> pd.DataFrame:
    """Normalize each financial series to base 100."""
    if prices.empty:
        raise ValueError("No price data available")

    if prices.iloc[0].isna().any() or (prices.iloc[0] <= 0).any():
        raise ValueError("Invalid initial prices")

    return 100 * prices / prices.iloc[0]
