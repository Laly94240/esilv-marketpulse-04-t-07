import pandas as pd

from src.analytics.performance import calculate_period_return


def calculate_relative_performance(prices: pd.DataFrame, benchmark: str = "^GSPC") -> pd.Series:
    """Calculate each instrument's performance relative to the benchmark."""
    if benchmark not in prices.columns:
        raise ValueError("Benchmark not found")

    returns = calculate_period_return(prices)

    return returns.drop(benchmark) - returns[benchmark]
