"""
AI Financial Report Analyzer
Sequential Task Agent powered by IBM watsonx.ai Granite + Streamlit
Supports: NSE (.NS), BSE (.BO), and US markets
"""

import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from ibm_watsonx_ai import Credentials
from ibm_watsonx_ai.foundation_models import ModelInference
from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as GenParams

# ─────────────────────────────────────────────
# CONFIGURATION
# ─────────────────────────────────────────────
WATSONX_API_KEY  = "7qkIw8728munyYAk7C0hgnqTc34jO8DQ7qW34GudlKOR"
WATSONX_PROJECT  = "6408233d-31c6-45b6-aa16-4c413c6af119"
WATSONX_URL      = "https://us-south.ml.cloud.ibm.com"
GRANITE_MODEL_ID = "ibm/granite-13b-instruct-v2"

# ─────────────────────────────────────────────
# PAGE SETUP
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="AI Investment Analyst",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# CUSTOM CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
    /* Main background */
    .main { background-color: #f7f8fa; }

    /* Metric cards */
    div[data-testid="metric-container"] {
        background-color: #ffffff;
        border: 1px solid #e5e7eb;
        border-radius: 8px;
        padding: 12px 16px;
    }

    /* Section headers */
    .section-header {
        font-size: 1.1rem;
        font-weight: 700;
        color: #1f2328;
        border-left: 4px solid #3b82d4;
        padding-left: 10px;
        margin: 20px 0 12px 0;
    }

    /* Recommendation card */
    .rec-buy  { background:#d1fae5; border:2px solid #10b981; border-radius:10px; padding:20px; }
    .rec-hold { background:#fef9c3; border:2px solid #f59e0b; border-radius:10px; padding:20px; }
    .rec-sell { background:#fee2e2; border:2px solid #ef4444; border-radius:10px; padding:20px; }

    /* AI output box */
    .ai-box {
        background: #ffffff;
        border: 1px solid #e5e7eb;
        border-radius: 8px;
        padding: 18px 22px;
        font-size: 0.92rem;
        line-height: 1.7;
        color: #1f2328;
    }

    /* Step badge */
    .step-badge {
        display:inline-block;
        background:#3b82d4;
        color:#fff;
        border-radius:50%;
        width:26px; height:26px;
        text-align:center;
        line-height:26px;
        font-weight:700;
        margin-right:8px;
        font-size:0.85rem;
    }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# HELPER: IBM Granite client
# ─────────────────────────────────────────────
@st.cache_resource(show_spinner=False)
def get_granite_model():
    """Initialise and cache the IBM Granite model client."""
    credentials = Credentials(
        url=WATSONX_URL,
        api_key=WATSONX_API_KEY,
    )
    model = ModelInference(
        model_id=GRANITE_MODEL_ID,
        credentials=credentials,
        project_id=WATSONX_PROJECT,
        params={
            GenParams.DECODING_METHOD: "greedy",
            GenParams.MAX_NEW_TOKENS: 800,
            GenParams.MIN_NEW_TOKENS: 50,
            GenParams.REPETITION_PENALTY: 1.1,
        },
    )
    return model


def ask_granite(prompt: str) -> str:
    """Send a prompt to IBM Granite and return the generated text."""
    try:
        model = get_granite_model()
        response = model.generate_text(prompt=prompt)
        return response.strip()
    except Exception as e:
        return f"⚠️ Granite error: {e}"


# ─────────────────────────────────────────────
# HELPER: Indian ticker resolver
# ─────────────────────────────────────────────
# Common Indian company name → base ticker mapping (expanded set)
INDIA_NAME_MAP = {
    # Banks
    "reliance":         "RELIANCE",
    "reliance industries": "RELIANCE",
    "tcs":              "TCS",
    "tata consultancy": "TCS",
    "tata consultancy services": "TCS",
    "infosys":          "INFY",
    "wipro":            "WIPRO",
    "hdfc bank":        "HDFCBANK",
    "hdfc":             "HDFCBANK",
    "icici bank":       "ICICIBANK",
    "icici":            "ICICIBANK",
    "axis bank":        "AXISBANK",
    "kotak mahindra":   "KOTAKBANK",
    "kotak":            "KOTAKBANK",
    "sbi":              "SBIN",
    "state bank":       "SBIN",
    "state bank of india": "SBIN",
    "bajaj finance":    "BAJFINANCE",
    "bajaj":            "BAJFINANCE",
    # IT
    "hcl":              "HCLTECH",
    "hcl technologies": "HCLTECH",
    "tech mahindra":    "TECHM",
    "tech m":           "TECHM",
    "ltimindtree":      "LTIM",
    "lti":              "LTIM",
    "mphasis":          "MPHASIS",
    "persistent":       "PERSISTENT",
    # Auto
    "maruti":           "MARUTI",
    "maruti suzuki":    "MARUTI",
    "tata motors":      "TATAMOTORS",
    "hero motocorp":    "HEROMOTOCO",
    "hero":             "HEROMOTOCO",
    "bajaj auto":       "BAJAJ-AUTO",
    "mahindra":         "M&M",
    "m&m":              "M&M",
    # Pharma
    "sun pharma":       "SUNPHARMA",
    "dr reddy":         "DRREDDY",
    "cipla":            "CIPLA",
    "divi's":           "DIVISLAB",
    "divis":            "DIVISLAB",
    # Energy/Infra
    "ongc":             "ONGC",
    "ntpc":             "NTPC",
    "power grid":       "POWERGRID",
    "adani ports":      "ADANIPORTS",
    "adani enterprises":"ADANIENT",
    "adani":            "ADANIENT",
    "ultratech cement": "ULTRACEMCO",
    "ultratech":        "ULTRACEMCO",
    "shree cement":     "SHREECEM",
    # Consumer
    "itc":              "ITC",
    "hindustan unilever":"HINDUNILVR",
    "hul":              "HINDUNILVR",
    "nestle":           "NESTLEIND",
    "britannia":        "BRITANNIA",
    "dabur":            "DABUR",
    "asian paints":     "ASIANPAINT",
    "titan":            "TITAN",
    "tata steel":       "TATASTEEL",
    "jsw steel":        "JSWSTEEL",
}

def resolve_indian_ticker(raw: str, exchange: str) -> str:
    """
    Given a raw input (company name or partial ticker), return the correct
    yfinance ticker with the right exchange suffix (.NS or .BO).
    """
    suffix = ".NS" if exchange == "NSE" else ".BO"
    cleaned = raw.strip().upper()

    # Already has exchange suffix — return as-is
    if cleaned.endswith(".NS") or cleaned.endswith(".BO"):
        return cleaned

    # Try name lookup first (case-insensitive)
    key = raw.strip().lower()
    if key in INDIA_NAME_MAP:
        return INDIA_NAME_MAP[key] + suffix

    # Otherwise treat input as the base ticker
    return cleaned + suffix


def resolve_ticker_auto(raw: str) -> tuple[str, str]:
    """
    Auto-detect exchange. Try NSE first, then BSE, then US.
    Returns (resolved_ticker, exchange_label).
    """
    cleaned = raw.strip().upper()

    # Already suffixed
    if cleaned.endswith(".NS"):
        return cleaned, "NSE"
    if cleaned.endswith(".BO"):
        return cleaned, "BSE"

    # Name map lookup — try NSE
    key = raw.strip().lower()
    if key in INDIA_NAME_MAP:
        base = INDIA_NAME_MAP[key]
        # Verify NSE first
        t = yf.Ticker(base + ".NS")
        h = t.history(period="5d")
        if not h.empty:
            return base + ".NS", "NSE"
        return base + ".BO", "BSE"

    # Try NSE suffix
    t = yf.Ticker(cleaned + ".NS")
    h = t.history(period="5d")
    if not h.empty:
        return cleaned + ".NS", "NSE"

    # Try BSE suffix
    t = yf.Ticker(cleaned + ".BO")
    h = t.history(period="5d")
    if not h.empty:
        return cleaned + ".BO", "BSE"

    # Fall back to raw (US ticker)
    return cleaned, "US"


# ─────────────────────────────────────────────
# HELPER: yfinance data fetch
# ─────────────────────────────────────────────
def fetch_financials(ticker_symbol: str) -> dict:
    """
    Fetch key financial metrics for a given ticker using yfinance.
    Returns a dict of metrics, historical price DataFrame, and raw info dict.
    """
    ticker = yf.Ticker(ticker_symbol)
    info   = ticker.info

    # Core financial metrics
    metrics = {
        "Current Price":   info.get("currentPrice")   or info.get("regularMarketPrice"),
        "Market Cap":      info.get("marketCap"),
        "Revenue":         info.get("totalRevenue"),
        "Net Income":      info.get("netIncomeToCommon"),
        "EPS":             info.get("trailingEps"),
        "PE Ratio":        info.get("trailingPE"),
        "Dividend Yield":  info.get("dividendYield"),
        "52W High":        info.get("fiftyTwoWeekHigh"),
        "52W Low":         info.get("fiftyTwoWeekLow"),
        "Sector":          info.get("sector", "N/A"),
        "Industry":        info.get("industry", "N/A"),
        "Beta":            info.get("beta"),
        "Currency":        info.get("currency", "USD"),
    }

    # 1-year historical price data for chart
    hist = ticker.history(period="1y")
    return metrics, hist, info


def currency_symbol(currency: str) -> str:
    """Return the display symbol for a currency code."""
    return {"INR": "₹", "USD": "$", "GBP": "£", "EUR": "€"}.get(currency.upper(), currency + " ")


def fmt_large(value, currency: str = "USD") -> str:
    """Format large numbers into readable strings (B / M / K) with correct currency symbol."""
    if value is None:
        return "N/A"
    sym   = currency_symbol(currency)
    value = float(value)
    if abs(value) >= 1e12:
        return f"{sym}{value/1e12:.2f}T"
    if abs(value) >= 1e9:
        return f"{sym}{value/1e9:.2f}B"
    if abs(value) >= 1e6:
        return f"{sym}{value/1e6:.2f}M"
    return f"{sym}{value:,.2f}"


def fmt_pct(value) -> str:
    if value is None:
        return "N/A"
    return f"{float(value)*100:.2f}%"


def fmt_num(value, decimals=2) -> str:
    if value is None:
        return "N/A"
    return f"{float(value):,.{decimals}f}"


# ─────────────────────────────────────────────
# HELPER: Plotly stock chart
# ─────────────────────────────────────────────
def build_stock_chart(hist: pd.DataFrame, company_name: str, ticker_symbol: str, currency: str = "USD"):
    """Build a candlestick + 50-day MA chart using Plotly."""
    fig = go.Figure()

    # Candlestick trace
    fig.add_trace(go.Candlestick(
        x=hist.index,
        open=hist["Open"],
        high=hist["High"],
        low=hist["Low"],
        close=hist["Close"],
        name="Price",
        increasing_line_color="#10b981",
        decreasing_line_color="#ef4444",
    ))

    # 50-day moving average
    hist["MA50"] = hist["Close"].rolling(50).mean()
    fig.add_trace(go.Scatter(
        x=hist.index,
        y=hist["MA50"],
        mode="lines",
        name="50-Day MA",
        line=dict(color="#3b82d4", width=1.5, dash="dot"),
    ))

    sym = currency_symbol(currency)
    fig.update_layout(
        title=f"{company_name} ({ticker_symbol.upper()}) — 1-Year Price Chart",
        xaxis_title="Date",
        yaxis_title=f"Price ({sym})",
        plot_bgcolor="#ffffff",
        paper_bgcolor="#f7f8fa",
        font=dict(family="system-ui", size=13),
        legend=dict(orientation="h", y=1.05),
        xaxis_rangeslider_visible=False,
        height=420,
        margin=dict(l=40, r=20, t=60, b=40),
    )
    return fig


# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    st.image(
        "https://upload.wikimedia.org/wikipedia/commons/5/51/IBM_logo.svg",
        width=80,
    )
    st.markdown("## 📊 AI Investment Analyst")
    st.caption("Powered by IBM watsonx.ai Granite")
    st.divider()

    st.markdown("### Company Lookup")

    # Exchange selector
    exchange = st.radio(
        "Exchange / Market",
        options=["Auto-Detect", "NSE (India)", "BSE (India)", "US / Global"],
        index=0,
        horizontal=False,
    )

    company_name = st.text_input(
        "Company Name or Ticker",
        placeholder="e.g. Reliance, INFY, TCS, AAPL",
    )

    st.caption(
        "💡 **Indian stocks:** enter the company name (e.g. *Reliance*, *HDFC Bank*) "
        "or the NSE/BSE base symbol (e.g. *RELIANCE*, *HDFCBANK*). "
        "No need to add **.NS** or **.BO** — it's added automatically."
    )

    analyze_btn = st.button("🔍 Analyze", type="primary", use_container_width=True)

    st.divider()
    st.markdown(
        "<small style='color:#57606a'>Data: Yahoo Finance · AI: IBM Granite<br>"
        "Supports NSE · BSE · NYSE · NASDAQ</small>",
        unsafe_allow_html=True,
    )


# ─────────────────────────────────────────────
# MAIN CONTENT
# ─────────────────────────────────────────────
st.markdown("# 📈 AI Financial Report Analyzer")
st.caption("A sequential task agent that fetches, analyzes, and recommends investments using IBM Granite.")

if not analyze_btn:
    # Landing state
    st.info("👈  Enter a company name or ticker in the sidebar, then click **Analyze** to begin.")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Powered by", "IBM Granite 13B")
    col2.metric("Data Source", "Yahoo Finance")
    col3.metric("Analysis Steps", "5 Sequential")
    col4.metric("Markets", "NSE · BSE · US")
    st.markdown("#### Example inputs")
    st.markdown(
        "| Company | What to type |\n"
        "|---|---|\n"
        "| Reliance Industries | `Reliance` or `RELIANCE` |\n"
        "| Tata Consultancy Services | `TCS` or `tata consultancy` |\n"
        "| HDFC Bank | `HDFC Bank` or `HDFCBANK` |\n"
        "| Infosys | `Infosys` or `INFY` |\n"
        "| Apple Inc. | `AAPL` (select US market) |\n"
        "| Tesla | `TSLA` (select US market) |"
    )
    st.stop()

# ── Validate input ────────────────────────────
if not company_name:
    st.error("Please enter a company name or ticker symbol.")
    st.stop()

# ─────────────────────────────────────────────
# STEP 1 — Resolve ticker
# ─────────────────────────────────────────────
with st.spinner("🔎 Resolving ticker symbol…"):
    if exchange == "Auto-Detect":
        ticker_symbol, detected_exchange = resolve_ticker_auto(company_name)
    elif exchange == "NSE (India)":
        ticker_symbol    = resolve_indian_ticker(company_name, "NSE")
        detected_exchange = "NSE"
    elif exchange == "BSE (India)":
        ticker_symbol    = resolve_indian_ticker(company_name, "BSE")
        detected_exchange = "BSE"
    else:
        # US / Global — use input as-is
        ticker_symbol     = company_name.strip().upper()
        detected_exchange = "US"

exchange_badge = {
    "NSE": "🇮🇳 NSE",
    "BSE": "🇮🇳 BSE",
    "US":  "🇺🇸 US",
}.get(detected_exchange, detected_exchange)

st.markdown(
    f'<div class="section-header"><span class="step-badge">1</span>'
    f'Resolved Ticker: <code>{ticker_symbol}</code> &nbsp;·&nbsp; {exchange_badge}</div>',
    unsafe_allow_html=True,
)

# ─────────────────────────────────────────────
# STEP 2 — Fetch Financial Data
# ─────────────────────────────────────────────
st.markdown('<div class="section-header"><span class="step-badge">2</span>Financial Data</div>', unsafe_allow_html=True)

with st.spinner(f"Fetching financial data for **{ticker_symbol}**…"):
    try:
        metrics, hist, info = fetch_financials(ticker_symbol)
    except Exception as e:
        st.error(f"Could not fetch data for ticker **{ticker_symbol}**: {e}")
        st.stop()

if hist.empty:
    st.error(f"No price history found for **{ticker_symbol}**. Please check the symbol.")
    st.stop()

# ── Determine display currency ────────────────
curr = metrics.get("Currency", "USD") or "USD"
price_label = "💵 Current Price" if curr == "USD" else f"{'💰' if curr == 'INR' else '💵'} Current Price ({curr})"

# ── Key metrics row ───────────────────────────
c1, c2, c3, c4 = st.columns(4)
c1.metric(price_label,          fmt_large(metrics["Current Price"], curr) if metrics["Current Price"] else "N/A")
c2.metric("🏢 Market Cap",      fmt_large(metrics["Market Cap"], curr))
c3.metric("📊 PE Ratio",        fmt_num(metrics["PE Ratio"]))
c4.metric("💰 Dividend Yield",  fmt_pct(metrics["Dividend Yield"]))

c5, c6, c7, c8 = st.columns(4)
c5.metric("📈 Revenue",         fmt_large(metrics["Revenue"], curr))
c6.metric("💹 Net Income",      fmt_large(metrics["Net Income"], curr))
c7.metric("🔢 EPS",             fmt_num(metrics["EPS"]))
c8.metric("⚡ Beta",            fmt_num(metrics["Beta"]))

# ── Financial summary table ───────────────────
st.markdown('<div class="section-header">Financial Summary Table</div>', unsafe_allow_html=True)

table_data = {
    "Metric": [
        "Current Price", "Market Cap", "Revenue", "Net Income",
        "EPS", "PE Ratio", "Dividend Yield", "52-Week High",
        "52-Week Low", "Beta", "Sector", "Industry",
    ],
    "Value": [
        fmt_large(metrics["Current Price"], curr) if metrics["Current Price"] else "N/A",
        fmt_large(metrics["Market Cap"], curr),
        fmt_large(metrics["Revenue"], curr),
        fmt_large(metrics["Net Income"], curr),
        fmt_num(metrics["EPS"]),
        fmt_num(metrics["PE Ratio"]),
        fmt_pct(metrics["Dividend Yield"]),
        fmt_large(metrics["52W High"], curr) if metrics["52W High"] else "N/A",
        fmt_large(metrics["52W Low"],  curr) if metrics["52W Low"]  else "N/A",
        fmt_num(metrics["Beta"]),
        metrics["Sector"],
        metrics["Industry"],
    ],
}
df_table = pd.DataFrame(table_data)
st.dataframe(df_table, use_container_width=True, hide_index=True)

# ── Stock price chart ─────────────────────────
st.markdown('<div class="section-header">📉 Stock Price Chart (1 Year)</div>', unsafe_allow_html=True)
fig = build_stock_chart(hist, company_name, ticker_symbol, curr)
st.plotly_chart(fig, use_container_width=True)

# ─────────────────────────────────────────────
# Build the shared financial context string
# ─────────────────────────────────────────────
financial_context = f"""
Company:         {company_name} (Ticker: {ticker_symbol.upper()}, Exchange: {detected_exchange})
Currency:        {curr}
Sector:          {metrics['Sector']}
Industry:        {metrics['Industry']}
Current Price:   {fmt_large(metrics['Current Price'], curr) if metrics['Current Price'] else 'N/A'}
Market Cap:      {fmt_large(metrics['Market Cap'], curr)}
Revenue:         {fmt_large(metrics['Revenue'], curr)}
Net Income:      {fmt_large(metrics['Net Income'], curr)}
EPS:             {fmt_num(metrics['EPS'])}
PE Ratio:        {fmt_num(metrics['PE Ratio'])}
Dividend Yield:  {fmt_pct(metrics['Dividend Yield'])}
52-Week High:    {fmt_large(metrics['52W High'], curr) if metrics['52W High'] else 'N/A'}
52-Week Low:     {fmt_large(metrics['52W Low'],  curr) if metrics['52W Low']  else 'N/A'}
Beta:            {fmt_num(metrics['Beta'])}
"""

# ─────────────────────────────────────────────
# STEP 3 — IBM Granite: Financial Analysis
# ─────────────────────────────────────────────
st.markdown('<div class="section-header"><span class="step-badge">3</span>AI Financial Analysis</div>', unsafe_allow_html=True)

prompt_analysis = f"""You are a professional investment analyst. Given the following financial data, provide a structured analysis.

{financial_context}

Please provide:
1. A concise summary of the company's current financial position.
2. Explanation of the key financial ratios (PE, EPS, Beta, Dividend Yield).
3. Main financial strengths of the company.
4. Main financial weaknesses or concerns.
5. Key risks investors should be aware of.

Be specific, factual, and professional."""

with st.spinner("🤖 IBM Granite is analyzing the financials…"):
    analysis_result = ask_granite(prompt_analysis)

st.markdown('<div class="ai-box">' + analysis_result.replace("\n", "<br>") + '</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────
# STEP 4 — IBM Granite: Industry Comparison
# ─────────────────────────────────────────────
st.markdown('<div class="section-header"><span class="step-badge">4</span>Industry Comparison</div>', unsafe_allow_html=True)

prompt_industry = f"""You are a professional investment analyst. Compare the following company's performance against general industry expectations and benchmarks.

{financial_context}

Please:
1. Compare the company's PE ratio against typical industry averages.
2. Assess whether revenue and profit margins appear competitive for this sector.
3. Evaluate how the company's growth metrics compare to industry norms.
4. Comment on the dividend yield relative to sector peers.
5. Provide an overall industry standing assessment (Leader / Average / Laggard).

Be specific and use the provided financial data as evidence."""

with st.spinner("🤖 IBM Granite is comparing against industry benchmarks…"):
    industry_result = ask_granite(prompt_industry)

st.markdown('<div class="ai-box">' + industry_result.replace("\n", "<br>") + '</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────
# STEP 5 — IBM Granite: Investment Recommendation
# ─────────────────────────────────────────────
st.markdown('<div class="section-header"><span class="step-badge">5</span>Investment Recommendation</div>', unsafe_allow_html=True)

prompt_recommendation = f"""You are a senior investment advisor. Based on the financial data below, provide a clear investment recommendation.

{financial_context}

Your response MUST follow this exact structure:

RECOMMENDATION: [BUY / HOLD / SELL]

RATIONALE:
- [Reason 1]
- [Reason 2]
- [Reason 3]

TARGET HORIZON: [Short-term / Medium-term / Long-term]

RISK LEVEL: [Low / Medium / High]

SUMMARY:
[One or two sentence summary for a non-expert investor]

Be decisive, clear, and back your recommendation with specific data points from above."""

with st.spinner("🤖 IBM Granite is formulating the investment recommendation…"):
    recommendation_result = ask_granite(prompt_recommendation)

# ── Parse recommendation keyword for card color ──
rec_upper = recommendation_result.upper()
if "RECOMMENDATION: BUY" in rec_upper or rec_upper.startswith("BUY"):
    rec_class = "rec-buy"
    rec_emoji = "🟢"
    rec_label = "BUY"
elif "RECOMMENDATION: SELL" in rec_upper or rec_upper.startswith("SELL"):
    rec_class = "rec-sell"
    rec_emoji = "🔴"
    rec_label = "SELL"
else:
    rec_class = "rec-hold"
    rec_emoji = "🟡"
    rec_label = "HOLD"

st.markdown(
    f'<div class="{rec_class}">'
    f'<h3 style="margin:0 0 10px 0">{rec_emoji} Recommendation: {rec_label}</h3>'
    f'<div style="font-size:0.93rem;line-height:1.8">'
    + recommendation_result.replace("\n", "<br>")
    + "</div></div>",
    unsafe_allow_html=True,
)

# ─────────────────────────────────────────────
# STEP 6 — Full Dashboard Summary
# ─────────────────────────────────────────────
st.divider()
st.markdown("## 📋 Complete Analysis Dashboard")

tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Financials", "📉 Price Chart", "🤖 AI Analysis", "🎯 Recommendation"
])

with tab1:
    st.markdown(f"### {company_name} — Key Financial Metrics")
    st.dataframe(df_table, use_container_width=True, hide_index=True)

    # Simple bar chart of core numeric metrics
    bar_metrics = {}
    if metrics["Revenue"]    is not None: bar_metrics["Revenue"]    = float(metrics["Revenue"])    / 1e9
    if metrics["Net Income"] is not None: bar_metrics["Net Income"] = float(metrics["Net Income"]) / 1e9
    if metrics["Market Cap"] is not None: bar_metrics["Market Cap"] = float(metrics["Market Cap"]) / 1e9

    curr_sym = currency_symbol(curr)
    if bar_metrics:
        bar_fig = px.bar(
            x=list(bar_metrics.keys()),
            y=list(bar_metrics.values()),
            labels={"x": "Metric", "y": f"Value (Billions {curr_sym})"},
            title=f"Revenue vs Net Income vs Market Cap (in Billions {curr_sym})",
            color=list(bar_metrics.keys()),
            color_discrete_sequence=["#3b82d4", "#10b981", "#7c5cd8"],
        )
        bar_fig.update_layout(
            plot_bgcolor="#ffffff",
            paper_bgcolor="#f7f8fa",
            showlegend=False,
            height=350,
        )
        st.plotly_chart(bar_fig, use_container_width=True)

with tab2:
    st.plotly_chart(fig, use_container_width=True)

    # Volume chart
    vol_fig = go.Figure(go.Bar(
        x=hist.index,
        y=hist["Volume"],
        name="Volume",
        marker_color="#3b82d4",
        opacity=0.6,
    ))
    vol_fig.update_layout(
        title="Trading Volume (1 Year)",
        xaxis_title="Date",
        yaxis_title="Volume",
        plot_bgcolor="#ffffff",
        paper_bgcolor="#f7f8fa",
        height=250,
        margin=dict(l=40, r=20, t=50, b=40),
    )
    st.plotly_chart(vol_fig, use_container_width=True)

with tab3:
    st.markdown("#### Financial Position & Ratios")
    st.markdown('<div class="ai-box">' + analysis_result.replace("\n", "<br>") + '</div>', unsafe_allow_html=True)
    st.markdown("#### Industry Comparison")
    st.markdown('<div class="ai-box">' + industry_result.replace("\n", "<br>") + '</div>', unsafe_allow_html=True)

with tab4:
    st.markdown(
        f'<div class="{rec_class}" style="margin-top:10px">'
        f'<h3 style="margin:0 0 10px 0">{rec_emoji} Final Recommendation: {rec_label}</h3>'
        f'<div style="font-size:0.95rem;line-height:1.9">'
        + recommendation_result.replace("\n", "<br>")
        + "</div></div>",
        unsafe_allow_html=True,
    )

# ─────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────
st.divider()
st.markdown(
    "<p style='text-align:center;font-size:12px;color:#57606a'>"
    "AI Investment Analyst · Powered by IBM watsonx.ai Granite · Data via Yahoo Finance<br>"
    "⚠️ This analysis is for informational purposes only and does not constitute financial advice."
    "</p>",
    unsafe_allow_html=True,
)
