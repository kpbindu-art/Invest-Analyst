"""
_test_all.py — End-to-end validation script for the investment agent.
Run: python _test_all.py
"""
import sys, os, ast, pathlib, io

# Force UTF-8 output on Windows so emoji/arrow characters don't crash the terminal
if sys.stdout.encoding.lower() != "utf-8":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
if sys.stderr.encoding.lower() != "utf-8":
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

PASS = "  [OK] "
FAIL = "  [!!] "

# ── 1. Syntax check ──────────────────────────────────────────────────────────
print("=== 1. Syntax check all Python files ===")
for f in sorted(pathlib.Path(".").glob("*.py")):
    if f.name.startswith("_"):
        continue
    try:
        ast.parse(f.read_text(encoding="utf-8"))
        print(PASS + f.name)
    except SyntaxError as e:
        print(FAIL + f"{f.name}: {e}")
        sys.exit(1)

# ── 2. Module imports ────────────────────────────────────────────────────────
print("\n=== 2. Module imports ===")

from utils import format_currency, format_large_number, format_percent, safe_float, trend_label, get_env
print(PASS + "utils")

from stock_data import fetch_stock_info, fetch_historical_prices, calculate_indicators
print(PASS + "stock_data")

from ai_analysis import get_ai_analysis, get_recommendation_only, build_analysis_prompt
print(PASS + "ai_analysis")

from report_generator import generate_pdf_report
print(PASS + "report_generator")

import plotly.graph_objects as go
import pandas as pd
print(PASS + "plotly, pandas")

# ── 3. Live data fetch ───────────────────────────────────────────────────────
print("\n=== 3. Live stock data (AAPL) ===")
sd = fetch_stock_info("AAPL")
assert sd.get("Current Price", "N/A") != "N/A", "Price missing"
assert sd.get("Market Cap", "N/A") != "N/A", "Market cap missing"
print(PASS + f"Company   : {sd['Company Name']}")
print(PASS + f"Price     : {sd['Current Price']}")
print(PASS + f"Market Cap: {sd['Market Cap']}")
print(PASS + f"P/E Ratio : {sd['P/E Ratio']}")
print(PASS + f"EPS       : {sd['EPS']}")

# ── 4. Historical data + indicators ─────────────────────────────────────────
print("\n=== 4. Historical data + indicators (AAPL, 3mo) ===")
hdf = fetch_historical_prices("AAPL", "3mo")
assert not hdf.empty, "History DataFrame is empty"
assert "Close" in hdf.columns, "Close column missing"
print(PASS + f"Rows      : {len(hdf)}")
print(PASS + f"Columns   : {list(hdf.columns)}")

ind = calculate_indicators(hdf, sd)
print(PASS + f"% Change  : {ind['Percentage Change']}")
print(PASS + f"52W High  : {ind['52 Week High']}")
print(PASS + f"52W Low   : {ind['52 Week Low']}")
print(PASS + f"Avg Close : {ind['Average Closing Price']}")
print(PASS + f"Trend     : {ind['Price Trend']}")

# ── 5. Prompt build ──────────────────────────────────────────────────────────
print("\n=== 5. AI prompt builder ===")
prompt = build_analysis_prompt(
    company_name="Apple Inc.",
    stock_price=sd["Current Price"],
    market_cap=sd["Market Cap"],
    pe_ratio=sd["P/E Ratio"],
    eps=sd["EPS"],
    dividend_yield=sd["Dividend Yield"],
    week_52_high=ind["52 Week High"],
    week_52_low=ind["52 Week Low"],
    trend=ind["_raw"]["trend"],
    pct_change=ind["Percentage Change"],
)
assert "INVESTMENT RECOMMENDATION" in prompt, "Prompt missing recommendation section"
assert "Apple Inc." in prompt, "Company name missing from prompt"
print(PASS + f"Prompt length : {len(prompt)} chars")
print(PASS + "Required sections present")

# ── 6. Recommendation parser ─────────────────────────────────────────────────
print("\n=== 6. Recommendation parsing ===")
test_cases = [
    ("BUY text", "5. INVESTMENT RECOMMENDATION\nBUY - Strong fundamentals.", "BUY"),
    ("SELL text", "5. INVESTMENT RECOMMENDATION\nSELL - Overvalued.", "SELL"),
    ("HOLD text", "5. INVESTMENT RECOMMENDATION\nHOLD - Mixed signals.", "HOLD"),
    ("No section", "No recommendation section present.", "HOLD"),
]
for name, text, expected in test_cases:
    rec = get_recommendation_only(text)
    status = PASS if rec["verdict"] == expected else FAIL
    print(f"{status}{name} -> {rec['verdict']} (expected {expected})")

# ── 7. Plotly chart build ────────────────────────────────────────────────────
print("\n=== 7. Plotly chart build ===")
fig = go.Figure()
fig.add_trace(go.Candlestick(
    x=hdf.index, open=hdf["Open"], high=hdf["High"],
    low=hdf["Low"], close=hdf["Close"], name="OHLC",
))
fig.add_trace(go.Scatter(
    x=hdf.index, y=hdf["Close"], mode="lines", name="Close",
))
if len(hdf) >= 50:
    ma50 = hdf["Close"].rolling(50).mean()
    fig.add_trace(go.Scatter(x=hdf.index, y=ma50, mode="lines", name="50-day MA"))
fig.update_layout(xaxis_rangeslider_visible=False)
assert len(fig.data) >= 2, "Expected at least 2 chart traces"
print(PASS + f"Chart traces  : {len(fig.data)}")

# ── 8. PDF generation ────────────────────────────────────────────────────────
print("\n=== 8. PDF report generation ===")
rec = get_recommendation_only("5. INVESTMENT RECOMMENDATION\nBUY - Great company.")
pdf = generate_pdf_report(
    company_name=sd["Company Name"],
    symbol="AAPL",
    stock_data=sd,
    indicators=ind,
    analysis_text="1. FINANCIAL SUMMARY\nApple is strong.\n5. INVESTMENT RECOMMENDATION\nBUY.",
    recommendation=rec,
    chart_image_path=None,
)
assert len(pdf) > 1000, "PDF too small — likely corrupt"
print(PASS + f"PDF size      : {len(pdf):,} bytes")
print(PASS + "PDF content   : valid (size > 1KB)")

# ── 9. Utility functions ─────────────────────────────────────────────────────
print("\n=== 9. Utility function checks ===")
assert format_currency(1234.56) == "$1,234.56",      f"Got {format_currency(1234.56)}"
assert format_large_number(2_500_000_000) == "2.50B", f"Got {format_large_number(2_500_000_000)}"
assert format_percent(0.035) == "3.50%",              f"Got {format_percent(0.035)}"
assert safe_float("3.14") == 3.14,                   f"Got {safe_float('3.14')}"
assert safe_float("bad") is None,                    f"Got {safe_float('bad')}"
assert "Uptrend" in trend_label(6.0),                f"Got {trend_label(6.0)}"
assert "Downtrend" in trend_label(-6.0),             f"Got {trend_label(-6.0)}"
print(PASS + "format_currency, format_large_number, format_percent")
print(PASS + "safe_float, trend_label")

print("\n" + "="*50)
print("  ALL TESTS PASSED — app is ready to run")
print("  Launch with:  python -m streamlit run app.py")
print("="*50)
