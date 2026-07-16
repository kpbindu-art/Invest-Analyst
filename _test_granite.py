"""
_test_granite.py — Live IBM Granite end-to-end test.
Run: python _test_granite.py
"""
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"), override=True)

print("=== Testing full AI analysis pipeline ===\n")

from stock_data import fetch_stock_info, fetch_historical_prices, calculate_indicators
from ai_analysis import get_ai_analysis, get_recommendation_only

# Step 1: Fetch live stock data
sd  = fetch_stock_info("AAPL")
hdf = fetch_historical_prices("AAPL", "3mo")
ind = calculate_indicators(hdf, sd)
print(f"Stock data : {sd['Company Name']} @ {sd['Current Price']}")
print(f"Trend      : {ind['Price Trend']}")
print()

# Step 2: Call IBM Granite
print("Calling IBM Granite (ibm/granite-4-h-small) ...")
analysis = get_ai_analysis(sd, ind)
print()
print("--- GRANITE RESPONSE (first 1000 chars) ---")
print(analysis[:1000])
print("..." if len(analysis) > 1000 else "")
print()

# Step 3: Parse recommendation
rec = get_recommendation_only(analysis)
print(f"Recommendation : {rec['verdict']}")
print()
print("=== SUCCESS — IBM Granite is fully connected ===")
