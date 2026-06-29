import math

import numpy as np
import pandas as pd


TRADING_DAYS = 252


def clean_price_series(prices: pd.Series) -> pd.Series:
    series = pd.to_numeric(prices, errors="coerce").replace([np.inf, -np.inf], np.nan)
    return series.dropna()


def calculate_drawdown(prices: pd.Series) -> pd.Series:
    series = clean_price_series(prices)
    if len(series) < 2 or series.iloc[0] == 0:
        return pd.Series(dtype=float)

    cumulative = series / series.iloc[0]
    running_max = cumulative.cummax()
    return cumulative / running_max - 1


def calculate_metrics(prices: pd.Series) -> dict:
    series = clean_price_series(prices)
    if len(series) < 2 or series.iloc[0] <= 0:
        return {
            "current_price": np.nan,
            "total_return": np.nan,
            "cagr": np.nan,
            "volatility": np.nan,
            "max_drawdown": np.nan,
            "sharpe": np.nan,
        }

    daily_returns = series.pct_change().dropna().replace([np.inf, -np.inf], np.nan).dropna()
    starting_price = series.iloc[0]
    ending_price = series.iloc[-1]
    total_return = ending_price / starting_price - 1

    elapsed_days = max((series.index[-1] - series.index[0]).days, 1) if hasattr(series.index, "__iter__") else len(series)
    years = max(elapsed_days / 365.25, len(series) / TRADING_DAYS, 1 / TRADING_DAYS)
    cagr = (ending_price / starting_price) ** (1 / years) - 1 if starting_price > 0 else np.nan

    volatility = daily_returns.std(ddof=1) * math.sqrt(TRADING_DAYS) if len(daily_returns) >= 2 else np.nan
    drawdown = calculate_drawdown(series)
    max_drawdown = drawdown.min() if not drawdown.empty else np.nan

    std = daily_returns.std(ddof=1) if len(daily_returns) >= 2 else np.nan
    sharpe = daily_returns.mean() / std * math.sqrt(TRADING_DAYS) if std and not np.isclose(std, 0) else np.nan

    return {
        "current_price": ending_price,
        "total_return": total_return,
        "cagr": cagr,
        "volatility": volatility,
        "max_drawdown": max_drawdown,
        "sharpe": sharpe,
    }


def normalize_to_100(prices: pd.Series) -> pd.Series:
    series = clean_price_series(prices)
    if series.empty or series.iloc[0] == 0:
        return pd.Series(dtype=float)
    return series / series.iloc[0] * 100

