# ai_analysis.py
# ─────────────────────────────────────────────────────────────────────────────
# Step 5 & 6: Connect to IBM watsonx.ai Granite and generate AI analysis
# Uses the modern chat completions API (ibm/granite-4-h-small)
# ─────────────────────────────────────────────────────────────────────────────

from ibm_watsonx_ai import Credentials
from ibm_watsonx_ai.foundation_models import ModelInference
from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as GenParams
from utils import get_env


# IBM Granite model — granite-4-h-small is the latest available Granite model
GRANITE_MODEL_ID = "ibm/granite-4-h-small"

# Default watsonx.ai service URL — US South region.
# Users only need to override this if they are on a different IBM Cloud region.
WATSONX_DEFAULT_URL = "https://us-south.ml.cloud.ibm.com"


def _get_model() -> ModelInference:
    """
    Initialise and return an IBM Granite ModelInference client.
    Credentials are read fresh each call so that .env changes take effect
    without restarting the app.
    Only WATSONX_API_KEY and WATSONX_PROJECT_ID are required.
    WATSONX_URL is optional — defaults to US South if not set.
    Raises EnvironmentError if required credentials are missing.
    """
    # ── Read credentials; URL has a hardcoded default so it is never required ──
    api_key    = get_env("WATSONX_API_KEY")
    project_id = get_env("WATSONX_PROJECT_ID")
    url        = get_env("WATSONX_URL") or WATSONX_DEFAULT_URL  # always has a value

    if not api_key or not project_id:
        raise EnvironmentError(
            "IBM watsonx.ai credentials are not set.\n"
            "Please add the following to your .env file:\n"
            "  WATSONX_API_KEY    = your IBM Cloud API key\n"
            "  WATSONX_PROJECT_ID = your watsonx.ai project ID"
        )

    credentials = Credentials(
        url=url,
        api_key=api_key,
    )

    model = ModelInference(
        model_id=GRANITE_MODEL_ID,
        credentials=credentials,
        project_id=project_id,
    )

    return model


def build_analysis_prompt(
    company_name    : str,
    stock_price     : str,
    market_cap      : str,
    pe_ratio        : str,
    eps             : str,
    dividend_yield  : str,
    week_52_high    : str,
    week_52_low     : str,
    trend           : str,
    pct_change      : str,
) -> str:
    """
    Build the structured prompt that is sent to IBM Granite for financial analysis.
    """
    prompt = f"""You are a professional investment analyst. Analyze the following company's
financial data and provide a clear, easy-to-understand report suitable for beginner investors.

--- COMPANY FINANCIAL DATA ---
Company Name   : {company_name}
Stock Price    : {stock_price}
Market Cap     : {market_cap}
P/E Ratio      : {pe_ratio}
EPS            : {eps}
Dividend Yield : {dividend_yield}
52 Week High   : {week_52_high}
52 Week Low    : {week_52_low}
Price Trend    : {trend}
% Change Today : {pct_change}

--- ANALYSIS REQUIRED ---
Please provide the following in your response:

1. FINANCIAL SUMMARY
   Write a brief 3–4 sentence overview of the company's current financial position.

2. STRENGTHS
   List 3 key financial or business strengths based on the data.

3. WEAKNESSES
   List 2–3 potential weaknesses or concerns.

4. RISKS
   Identify 2–3 investment risks an investor should be aware of.

5. INVESTMENT RECOMMENDATION
   Give a clear recommendation: BUY, HOLD, or SELL.
   Explain the reasoning in simple language (2–3 sentences).

6. CONCLUSION
   Provide a one-paragraph conclusion suitable for a beginner investor.

Keep the language simple, clear, and professional.
"""
    return prompt


def get_ai_analysis(stock_data: dict, indicators: dict) -> str:
    """
    Send financial data to IBM Granite and return the AI-generated analysis.

    Parameters
    ----------
    stock_data  : dict from stock_data.fetch_stock_info()
    indicators  : dict from stock_data.calculate_indicators()

    Returns
    -------
    str — formatted AI analysis text from IBM Granite.
    """
    raw_indicators = indicators.get("_raw", {})

    prompt = build_analysis_prompt(
        company_name   = stock_data.get("Company Name", "N/A"),
        stock_price    = stock_data.get("Current Price", "N/A"),
        market_cap     = stock_data.get("Market Cap", "N/A"),
        pe_ratio       = stock_data.get("P/E Ratio", "N/A"),
        eps            = stock_data.get("EPS", "N/A"),
        dividend_yield = stock_data.get("Dividend Yield", "N/A"),
        week_52_high   = stock_data.get("52 Week High", "N/A"),
        week_52_low    = stock_data.get("52 Week Low", "N/A"),
        trend          = raw_indicators.get("trend", "N/A"),
        pct_change     = indicators.get("Percentage Change", "N/A"),
    )

    model = _get_model()

    # Use the modern chat API — generates higher quality structured responses
    messages = [
        {"role": "system", "content": "You are a professional investment analyst who explains financial data clearly to beginner investors."},
        {"role": "user",   "content": prompt},
    ]

    response = model.chat(
        messages=messages,
        params={
            GenParams.MAX_NEW_TOKENS    : 1024,
            GenParams.TEMPERATURE       : 0.3,
            GenParams.TOP_P             : 0.9,
            GenParams.REPETITION_PENALTY: 1.1,
        },
    )

    # Extract text from chat response structure
    return response["choices"][0]["message"]["content"].strip()


def get_recommendation_only(analysis_text: str) -> dict:
    """
    Parse the INVESTMENT RECOMMENDATION section from the full AI analysis.

    Returns
    -------
    dict with keys: 'verdict' (BUY / HOLD / SELL) and 'reason' (str).
    Falls back gracefully if parsing fails.
    """
    verdict = "HOLD"  # safe default
    reason  = analysis_text  # use full text as fallback

    # Look for the recommendation section produced by the prompt
    lines = analysis_text.upper().splitlines()
    for i, line in enumerate(lines):
        if "INVESTMENT RECOMMENDATION" in line or "RECOMMENDATION" in line:
            # Scan the next few lines for BUY / HOLD / SELL keyword
            window = "\n".join(analysis_text.splitlines()[i : i + 6])
            if "BUY" in window.upper():
                verdict = "BUY"
            elif "SELL" in window.upper():
                verdict = "SELL"
            else:
                verdict = "HOLD"
            reason = window.strip()
            break

    return {"verdict": verdict, "reason": reason}
