from dataclasses import dataclass

import pandas as pd
import yfinance as yf


class DataServiceError(Exception):
    def __init__(self, message_key: str):
        self.message_key = message_key
        super().__init__(message_key)


@dataclass
class StockData:
    ticker: str
    data: pd.DataFrame
    price_column: str


def _flatten_columns(data: pd.DataFrame) -> pd.DataFrame:
    if isinstance(data.columns, pd.MultiIndex):
        flattened = []
        for col in data.columns:
            values = [str(part) for part in col if str(part) and str(part) != "nan"]
            flattened.append("_".join(values))
        data = data.copy()
        data.columns = flattened
    return data


def _find_column(data: pd.DataFrame, candidates: list[str]) -> str | None:
    columns = list(data.columns)
    for candidate in candidates:
        if candidate in columns:
            return candidate
    for column in columns:
        base_name = str(column).split("_")[0]
        if base_name in candidates:
            return column
    return None


def fetch_stock_data(ticker: str, period: str) -> StockData:
    clean_ticker = ticker.strip().upper()
    if not clean_ticker:
        raise DataServiceError("invalid_input")

    try:
        data = yf.download(
            clean_ticker,
            period=period,
            interval="1d",
            auto_adjust=False,
            progress=False,
            threads=False,
        )
    except Exception as exc:
        raise DataServiceError("network_error") from exc

    if data is None or data.empty:
        raise DataServiceError("ticker_not_found")

    data = _flatten_columns(data)
    price_column = _find_column(data, ["Adj Close", "Close"])
    volume_column = _find_column(data, ["Volume"])
    if not price_column:
        raise DataServiceError("missing_columns")

    result = data.copy()
    result["Price"] = pd.to_numeric(result[price_column], errors="coerce")
    if volume_column:
        result["Volume"] = pd.to_numeric(result[volume_column], errors="coerce")
    else:
        result["Volume"] = 0
    result = result.dropna(subset=["Price"])

    if len(result) < 2:
        raise DataServiceError("too_little_data")

    return StockData(ticker=clean_ticker, data=result, price_column="Price")


def parse_tickers(value: str, limit: int = 3) -> list[str]:
    tickers = [item.strip().upper() for item in value.split(",") if item.strip()]
    seen = []
    for ticker in tickers:
        if ticker not in seen:
            seen.append(ticker)
    if len(seen) > limit:
        raise DataServiceError("comparison_limit")
    if not seen:
        raise DataServiceError("invalid_input")
    return seen


def is_japanese_ticker(ticker: str) -> bool:
    return ticker.upper().endswith(".T")

