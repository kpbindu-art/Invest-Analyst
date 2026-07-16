# stock_data.py
# ─────────────────────────────────────────────────────────────────────────────
# Step 2 & 3: Fetch financial data and calculate basic indicators using yfinance
# ─────────────────────────────────────────────────────────────────────────────

import yfinance as yf
import pandas as pd
from utils import (
    format_currency,
    format_large_number,
    format_percent,
    safe_float,
    trend_label,
)


def fetch_stock_info(symbol: str) -> dict:
    """
    Fetch current stock snapshot data for *symbol* using yfinance.

    Returns a flat dictionary with labelled, display-ready values.
    Raises ValueError if the symbol is invalid or data is unavailable.
    """
    ticker = yf.Ticker(symbol)
    info = ticker.info  # dict from Yahoo Finance

    # Validate the response — Yahoo Finance returns a minimal dict for unknown symbols.
    # yfinance 1.5.x uses 'currentPrice'; older versions use 'regularMarketPrice'.
    _price_check = info.get("regularMarketPrice") or info.get("currentPrice")
    if not info or _price_check is None:
        raise ValueError(
            f"Could not find data for symbol '{symbol}'. "
            "Please check the symbol and try again."
        )

    # ── Raw numeric values (used later for calculations) ───────────────────
    current_price  = safe_float(info.get("currentPrice") or info.get("regularMarketPrice"))
    previous_close = safe_float(info.get("regularMarketPreviousClose") or info.get("previousClose"))
    open_price     = safe_float(info.get("regularMarketOpen") or info.get("open"))
    day_high       = safe_float(info.get("regularMarketDayHigh") or info.get("dayHigh"))
    day_low        = safe_float(info.get("regularMarketDayLow") or info.get("dayLow"))
    market_cap     = safe_float(info.get("marketCap"))
    pe_ratio       = safe_float(info.get("trailingPE"))
    eps            = safe_float(info.get("trailingEps"))
    dividend_yield = safe_float(info.get("dividendYield"))
    week_52_high   = safe_float(info.get("fiftyTwoWeekHigh"))
    week_52_low    = safe_float(info.get("fiftyTwoWeekLow"))

    # ── Formatted display dictionary ───────────────────────────────────────
    stock_data = {
        # Identification
        "Company Name"    : info.get("longName", symbol),
        "Symbol"          : symbol.upper(),
        "Sector"          : info.get("sector", "N/A"),
        "Industry"        : info.get("industry", "N/A"),

        # Pricing
        "Current Price"   : format_currency(current_price),
        "Previous Close"  : format_currency(previous_close),
        "Open Price"      : format_currency(open_price),
        "Day High"        : format_currency(day_high),
        "Day Low"         : format_currency(day_low),
        "52 Week High"    : format_currency(week_52_high),
        "52 Week Low"     : format_currency(week_52_low),

        # Fundamentals
        "Market Cap"      : format_large_number(market_cap),
        "P/E Ratio"       : f"{pe_ratio:.2f}" if pe_ratio else "N/A",
        "EPS"             : f"{eps:.2f}" if eps else "N/A",
        "Dividend Yield"  : format_percent(dividend_yield),
    }

    # ── Numeric values attached separately for calculations & AI prompt ────
    stock_data["_raw"] = {
        "current_price"  : current_price,
        "previous_close" : previous_close,
        "week_52_high"   : week_52_high,
        "week_52_low"    : week_52_low,
        "pe_ratio"       : pe_ratio,
        "eps"            : eps,
        "dividend_yield" : dividend_yield,
        "market_cap"     : market_cap,
    }

    return stock_data


def fetch_historical_prices(symbol: str, period: str = "1y") -> pd.DataFrame:
    """
    Download historical OHLCV data for *symbol*.

    Parameters
    ----------
    symbol : str  Stock ticker symbol.
    period : str  yfinance period string — "1mo", "6mo", "1y", "2y", "5y".

    Returns
    -------
    pd.DataFrame with a DatetimeIndex and columns: Open, High, Low, Close, Volume.
    Raises ValueError if no data is returned.
    """
    ticker = yf.Ticker(symbol)
    df = ticker.history(period=period)

    if df.empty:
        raise ValueError(
            f"No historical data found for '{symbol}'. "
            "The symbol may be delisted or incorrect."
        )

    df.index = pd.to_datetime(df.index)
    return df


def calculate_indicators(df: pd.DataFrame, stock_data: dict) -> dict:
    """
    Step 3 — Compute basic financial indicators from historical data.

    Parameters
    ----------
    df         : Historical price DataFrame (from fetch_historical_prices).
    stock_data : Info dict (from fetch_stock_info) — used for raw prices.

    Returns
    -------
    dict with human-readable indicator strings plus a '_raw' sub-dict.
    """
    raw = stock_data.get("_raw", {})

    current_price  = raw.get("current_price")
    previous_close = raw.get("previous_close")

    # Percentage change from previous close
    if current_price and previous_close:
        pct_change = ((current_price - previous_close) / previous_close) * 100
    else:
        pct_change = None

    # Average closing price over the selected period
    avg_close = df["Close"].mean() if not df.empty else None

    # Trend derived from recent price movement
    trend = trend_label(pct_change) if pct_change is not None else "N/A"

    indicators = {
        "Percentage Change"    : f"{pct_change:+.2f}%" if pct_change is not None else "N/A",
        "52 Week High"         : stock_data.get("52 Week High", "N/A"),
        "52 Week Low"          : stock_data.get("52 Week Low", "N/A"),
        "Average Closing Price": format_currency(avg_close) if avg_close else "N/A",
        "Price Trend"          : trend,
        "_raw": {
            "pct_change" : pct_change,
            "avg_close"  : float(avg_close) if avg_close else None,
            "trend"      : trend,
        },
    }

    return indicators
