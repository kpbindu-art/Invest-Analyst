# utils.py
# ─────────────────────────────────────────────────────────────────────────────
# Shared helper utilities used across the investment agent project.
# ─────────────────────────────────────────────────────────────────────────────

import os
from dotenv import load_dotenv

# Load environment variables from a .env file (if present)
load_dotenv()


def get_env(key: str, default: str = "") -> str:
    """Return an environment variable value, falling back to *default*."""
    return os.environ.get(key, default)


def format_currency(value, symbol: str = "$") -> str:
    """
    Format a numeric value as a currency string.

    Examples
    --------
    >>> format_currency(1234567.89)
    '$1,234,567.89'
    """
    if value is None:
        return "N/A"
    try:
        return f"{symbol}{float(value):,.2f}"
    except (TypeError, ValueError):
        return "N/A"


def format_large_number(value) -> str:
    """
    Abbreviate large numbers with B / M / K suffixes.

    Examples
    --------
    >>> format_large_number(2_500_000_000)
    '2.50B'
    """
    if value is None:
        return "N/A"
    try:
        value = float(value)
    except (TypeError, ValueError):
        return "N/A"

    if value >= 1_000_000_000_000:
        return f"{value / 1_000_000_000_000:.2f}T"
    if value >= 1_000_000_000:
        return f"{value / 1_000_000_000:.2f}B"
    if value >= 1_000_000:
        return f"{value / 1_000_000:.2f}M"
    if value >= 1_000:
        return f"{value / 1_000:.2f}K"
    return f"{value:.2f}"


def format_percent(value) -> str:
    """Format a decimal ratio as a percentage string (e.g. 0.034 → '3.40%')."""
    if value is None:
        return "N/A"
    try:
        return f"{float(value) * 100:.2f}%"
    except (TypeError, ValueError):
        return "N/A"


def safe_float(value, default=None):
    """Safely convert *value* to float; return *default* on failure."""
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def trend_label(pct_change: float) -> str:
    """
    Return a human-readable trend label based on percentage change.

    Parameters
    ----------
    pct_change:
        The percentage change value (not decimal; e.g. 3.5 means +3.5 %).
    """
    if pct_change > 5:
        return "📈 Strong Uptrend"
    if pct_change > 1:
        return "↗️  Mild Uptrend"
    if pct_change < -5:
        return "📉 Strong Downtrend"
    if pct_change < -1:
        return "↘️  Mild Downtrend"
    return "➡️  Sideways / Stable"
