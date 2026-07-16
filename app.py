# app.py
# ─────────────────────────────────────────────────────────────────────────────
# Sequential Task Agent – Investment Analyst
# Main Streamlit application — orchestrates all 7 steps sequentially.
# Run with:  streamlit run app.py
# ─────────────────────────────────────────────────────────────────────────────

import os
import sys
import tempfile

# Ensure sibling modules (stock_data, ai_analysis, etc.) are importable
# regardless of the working directory from which streamlit is launched.
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import streamlit as st
import plotly.graph_objects as go
import pandas as pd

from stock_data      import fetch_stock_info, fetch_historical_prices, calculate_indicators
from ai_analysis     import get_ai_analysis, get_recommendation_only
from report_generator import generate_pdf_report

# ─────────────────────────────────────────────────────────────────────────────
# Page configuration
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Investment Analyst Agent",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS (professional dark-blue theme) ─────────────────────────────────
st.markdown("""
<style>
    /* Main background */
    .stApp { background-color: #f0f4f8; }

    /* Sidebar */
    [data-testid="stSidebar"] { background-color: #1a3c5e; color: white; }
    [data-testid="stSidebar"] label { color: #cbd5e1 !important; }
    [data-testid="stSidebar"] .stTextInput input { border-radius: 6px; }

    /* Section headers */
    .section-header {
        background: linear-gradient(90deg, #1a3c5e, #2563eb);
        color: white;
        padding: 10px 18px;
        border-radius: 8px;
        font-size: 1.05rem;
        font-weight: 600;
        margin: 18px 0 10px 0;
    }

    /* Recommendation cards */
    .card-buy  { background:#dcfce7; border-left:6px solid #16a34a;
                 padding:16px; border-radius:8px; }
    .card-hold { background:#fef9c3; border-left:6px solid #d97706;
                 padding:16px; border-radius:8px; }
    .card-sell { background:#fee2e2; border-left:6px solid #dc2626;
                 padding:16px; border-radius:8px; }

    /* Metric tiles */
    [data-testid="metric-container"] {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 10px;
    }

    /* Step badge */
    .step-badge {
        display:inline-block;
        background:#2563eb;
        color:white;
        border-radius:50%;
        width:28px; height:28px;
        text-align:center; line-height:28px;
        font-weight:bold; font-size:0.85rem;
        margin-right:8px;
    }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# Sidebar — Step 1: User Input
# ─────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 📊 Investment Analyst")
    st.markdown("*Sequential Task Agent powered by IBM Granite*")
    st.markdown("---")

    st.markdown("### 🔍 Step 1 – Enter Stock Details")
    company_name = st.text_input("Company Name", placeholder="e.g. Apple Inc.")
    symbol       = st.text_input("Stock Symbol", placeholder="e.g. AAPL, TCS.NS")
    period       = st.selectbox(
        "Historical Period",
        options=["1mo", "3mo", "6mo", "1y", "2y", "5y"],
        index=3,
    )
    analyze_btn  = st.button("🚀 Analyze", use_container_width=True, type="primary")

    st.markdown("---")
    st.markdown("#### 🔐 Credentials")
    st.markdown(
        "Set **`WATSONX_API_KEY`** and **`WATSONX_PROJECT_ID`** "
        "in a `.env` file.  \n"
        "`WATSONX_URL` defaults to US-South and is optional."
    )
    st.markdown("---")
    st.caption("FDP Demonstration — IBM watsonx.ai Granite")


# ─────────────────────────────────────────────────────────────────────────────
# Main page header
# ─────────────────────────────────────────────────────────────────────────────
st.title("📈 Sequential Task Agent – Investment Analyst")
st.markdown(
    "This agent automatically executes **7 sequential tasks** — "
    "from data fetching to AI-powered investment recommendations — "
    "using **IBM Granite** on **watsonx.ai**."
)

if not analyze_btn:
    st.info("👈  Enter a company name and stock symbol in the sidebar, then click **Analyze**.")
    st.stop()

if not symbol.strip():
    st.error("Please enter a stock symbol before analyzing.")
    st.stop()

symbol = symbol.strip().upper()
company_display = company_name.strip() or symbol


# ─────────────────────────────────────────────────────────────────────────────
# STEP 2 – Fetch Financial Data
# ─────────────────────────────────────────────────────────────────────────────
st.markdown('<div class="section-header"><span class="step-badge">2</span>Fetching Financial Data</div>', unsafe_allow_html=True)

with st.spinner(f"Fetching financial data for {symbol} ..."):
    try:
        stock_data = fetch_stock_info(symbol)
    except ValueError as e:
        st.error(f"❌ {e}")
        st.stop()
    except Exception as e:
        st.error(f"❌ Unexpected error while fetching data: {e}")
        st.stop()

# Display snapshot metrics in columns
raw = stock_data.get("_raw", {})
col1, col2, col3, col4 = st.columns(4)
col1.metric("💵 Current Price",   stock_data.get("Current Price", "N/A"))
col2.metric("📉 Previous Close",  stock_data.get("Previous Close", "N/A"))
col3.metric("🏢 Market Cap",      stock_data.get("Market Cap", "N/A"))
col4.metric("📊 P/E Ratio",       stock_data.get("P/E Ratio", "N/A"))

# Full data table
display_keys = [
    "Company Name", "Symbol", "Sector", "Industry",
    "Current Price", "Previous Close", "Open Price",
    "Day High", "Day Low", "52 Week High", "52 Week Low",
    "Market Cap", "P/E Ratio", "EPS", "Dividend Yield",
]
table_data = {k: stock_data[k] for k in display_keys if k in stock_data}
df_display = pd.DataFrame(table_data.items(), columns=["Metric", "Value"])
st.dataframe(df_display, use_container_width=True, hide_index=True)


# ─────────────────────────────────────────────────────────────────────────────
# STEP 3 – Financial Indicators
# ─────────────────────────────────────────────────────────────────────────────
st.markdown('<div class="section-header"><span class="step-badge">3</span>Financial Indicators</div>', unsafe_allow_html=True)

with st.spinner("Calculating financial indicators..."):
    try:
        hist_df = fetch_historical_prices(symbol, period=period)
        indicators = calculate_indicators(hist_df, stock_data)
    except ValueError as e:
        st.error(f"❌ {e}")
        st.stop()
    except Exception as e:
        st.error(f"❌ Error calculating indicators: {e}")
        st.stop()

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("% Change",       indicators.get("Percentage Change", "N/A"))
c2.metric("52W High",       indicators.get("52 Week High", "N/A"))
c3.metric("52W Low",        indicators.get("52 Week Low", "N/A"))
c4.metric("Avg Close",      indicators.get("Average Closing Price", "N/A"))
c5.metric("Trend",          indicators.get("Price Trend", "N/A"))


# ─────────────────────────────────────────────────────────────────────────────
# STEP 4 – Stock Price Chart
# ─────────────────────────────────────────────────────────────────────────────
st.markdown('<div class="section-header"><span class="step-badge">4</span>Stock Price Chart</div>', unsafe_allow_html=True)

# Build an interactive Plotly candlestick + closing-price chart
fig = go.Figure()

# Candlestick trace
fig.add_trace(go.Candlestick(
    x=hist_df.index,
    open=hist_df["Open"],
    high=hist_df["High"],
    low=hist_df["Low"],
    close=hist_df["Close"],
    name="OHLC",
    increasing_line_color="#16a34a",
    decreasing_line_color="#dc2626",
))

# Closing price line
fig.add_trace(go.Scatter(
    x=hist_df.index,
    y=hist_df["Close"],
    mode="lines",
    name="Close Price",
    line=dict(color="#2563eb", width=1.5, dash="dot"),
))

# 50-day moving average
if len(hist_df) >= 50:
    ma50 = hist_df["Close"].rolling(50).mean()
    fig.add_trace(go.Scatter(
        x=hist_df.index,
        y=ma50,
        mode="lines",
        name="50-day MA",
        line=dict(color="#d97706", width=1.5),
    ))

fig.update_layout(
    title=f"{company_display} ({symbol}) — Historical Prices ({period})",
    xaxis_title="Date",
    yaxis_title="Price (USD)",
    xaxis_rangeslider_visible=False,
    template="plotly_white",
    legend=dict(orientation="h", yanchor="bottom", y=1.02),
    height=480,
)

st.plotly_chart(fig, use_container_width=True)

# Save chart as PNG for PDF export (best-effort)
chart_image_path = None
try:
    tmp_chart = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
    fig.write_image(tmp_chart.name, width=900, height=420)
    chart_image_path = tmp_chart.name
except Exception:
    pass  # kaleido may not be installed; the PDF will skip the chart


# ─────────────────────────────────────────────────────────────────────────────
# STEP 5 – AI Analysis using IBM Granite
# ─────────────────────────────────────────────────────────────────────────────
st.markdown('<div class="section-header"><span class="step-badge">5</span>AI Financial Analysis — IBM Granite</div>', unsafe_allow_html=True)

with st.spinner("🤖 Sending data to IBM Granite for analysis..."):
    try:
        analysis_text = get_ai_analysis(stock_data, indicators)
    except EnvironmentError as e:
        st.error(f"🔐 Credential Error: {e}")
        analysis_text = (
            "⚠️ IBM watsonx.ai credentials are not configured. "
            "Add WATSONX_API_KEY and WATSONX_PROJECT_ID to your .env file."
        )
    except Exception as e:
        st.error(f"❌ AI analysis failed: {e}")
        analysis_text = f"Analysis unavailable: {e}"

st.markdown("#### 📝 Granite Analysis")
st.markdown(
    f'<div style="background:white;padding:20px;border-radius:8px;'
    f'border:1px solid #e2e8f0;white-space:pre-wrap;font-size:0.92rem;'
    f'line-height:1.7;">{analysis_text}</div>',
    unsafe_allow_html=True,
)


# ─────────────────────────────────────────────────────────────────────────────
# STEP 6 – Investment Recommendation
# ─────────────────────────────────────────────────────────────────────────────
st.markdown('<div class="section-header"><span class="step-badge">6</span>Investment Recommendation</div>', unsafe_allow_html=True)

recommendation = get_recommendation_only(analysis_text)
verdict = recommendation.get("verdict", "HOLD").upper()
reason  = recommendation.get("reason", "")

card_class = {"BUY": "card-buy", "SELL": "card-sell"}.get(verdict, "card-hold")
verdict_emoji = {"BUY": "✅", "SELL": "❌", "HOLD": "⚠️"}.get(verdict, "⚠️")

st.markdown(
    f'<div class="{card_class}">'
    f'<h2 style="margin:0 0 8px 0;">{verdict_emoji} {verdict}</h2>'
    f'<p style="margin:0;font-size:0.95rem;">{reason}</p>'
    f'</div>',
    unsafe_allow_html=True,
)


# ─────────────────────────────────────────────────────────────────────────────
# STEP 7 – Final Report & PDF Download
# ─────────────────────────────────────────────────────────────────────────────
st.markdown('<div class="section-header"><span class="step-badge">7</span>Final Report — Download PDF</div>', unsafe_allow_html=True)

st.markdown("""
**Your report includes:**
- ✅ Company Information
- ✅ Financial Data Table
- ✅ Financial Indicators
- ✅ Stock Price Chart
- ✅ AI-Generated Analysis (IBM Granite)
- ✅ Investment Recommendation
""")

with st.spinner("Generating PDF report..."):
    try:
        pdf_bytes = generate_pdf_report(
            company_name     = stock_data.get("Company Name", company_display),
            symbol           = symbol,
            stock_data       = stock_data,
            indicators       = indicators,
            analysis_text    = analysis_text,
            recommendation   = recommendation,
            chart_image_path = chart_image_path,
        )
        st.download_button(
            label     = "📥 Download Full Report (PDF)",
            data      = pdf_bytes,
            file_name = f"{symbol}_investment_report.pdf",
            mime      = "application/pdf",
            use_container_width=True,
            type      = "primary",
        )
    except Exception as e:
        st.error(f"❌ Could not generate PDF: {e}")

# Clean up temporary chart file
if chart_image_path and os.path.exists(chart_image_path):
    try:
        os.unlink(chart_image_path)
    except OSError:
        pass

st.markdown("---")
st.caption(
    "⚠️ This application is for educational and demonstration purposes only. "
    "It does not constitute financial advice."
)
