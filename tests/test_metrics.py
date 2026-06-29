import math

import numpy as np
import pandas as pd

from metrics import calculate_drawdown, calculate_metrics


def test_total_return():
    prices = pd.Series([100, 110], index=pd.to_datetime(["2024-01-01", "2025-01-01"]))
    values = calculate_metrics(prices)
    assert math.isclose(values["total_return"], 0.10)


def test_cagr_for_one_year_period():
    prices = pd.Series([100, 121], index=pd.to_datetime(["2024-01-01", "2025-01-01"]))
    values = calculate_metrics(prices)
    assert math.isclose(values["cagr"], 0.21, rel_tol=0.01)


def test_annualized_volatility():
    prices = pd.Series([100, 101, 99, 102], index=pd.date_range("2024-01-01", periods=4))
    daily_returns = prices.pct_change().dropna()
    values = calculate_metrics(prices)
    expected = daily_returns.std(ddof=1) * np.sqrt(252)
    assert math.isclose(values["volatility"], expected)


def test_max_drawdown():
    prices = pd.Series([100, 120, 90, 110], index=pd.date_range("2024-01-01", periods=4))
    drawdown = calculate_drawdown(prices)
    assert math.isclose(drawdown.min(), -0.25)


def test_sharpe_ratio():
    prices = pd.Series([100, 102, 101, 104], index=pd.date_range("2024-01-01", periods=4))
    daily_returns = prices.pct_change().dropna()
    values = calculate_metrics(prices)
    expected = daily_returns.mean() / daily_returns.std(ddof=1) * np.sqrt(252)
    assert math.isclose(values["sharpe"], expected)


def test_sharpe_returns_nan_when_std_is_zero():
    prices = pd.Series([100, 100, 100], index=pd.date_range("2024-01-01", periods=3))
    values = calculate_metrics(prices)
    assert np.isnan(values["sharpe"])
