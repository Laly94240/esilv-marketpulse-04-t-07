import numpy as np
import pandas as pd

from src.analytics.returns import calculate_daily_returns


def calculate_annualized_volatility(prices: pd.DataFrame, trading_days: int = 252) -> pd.Series:
    """Calculate annualized volatility."""
    returns = calculate_daily_returns(prices)

    return returns.std() * np.sqrt(trading_days)


def calculate_sharpe_ratio(
    prices: pd.DataFrame,
    risk_free_rate: float = 0.0,
    trading_days: int = 252,
) -> pd.Series:
    """Calculate the annualized Sharpe ratio."""
    returns = calculate_daily_returns(prices)
    annual_return = returns.mean() * trading_days
    volatility = calculate_annualized_volatility(prices, trading_days)

    return (annual_return - risk_free_rate) / volatility.replace(0, np.nan)


def calculate_max_drawdown(prices: pd.DataFrame) -> pd.Series:
    """Calculate the maximum drawdown."""
    running_max = prices.cummax()
    drawdown = prices / running_max - 1

    return drawdown.min()


def calculate_correlation(prices: pd.DataFrame) -> pd.DataFrame:
    """Calculate the correlation matrix of daily returns."""
    returns = calculate_daily_returns(prices)

    return returns.corr()
