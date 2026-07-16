# Sequential Task Agent – Investment Analyst

> **Faculty Development Program (FDP) Demonstration**  
> Powered by **IBM Granite on watsonx.ai** · Built with **Python + Streamlit**

---

## 🎯 What This Project Does

This application demonstrates how an AI agent can automatically perform a **chain of investment analysis tasks** end-to-end using IBM Granite Large Language Models.

| Step | Task | Technology |
|------|------|-----------|
| 1 | User enters company name & stock symbol | Streamlit |
| 2 | Fetch live financial data | yfinance |
| 3 | Calculate financial indicators | Pandas |
| 4 | Display interactive stock chart | Plotly |
| 5 | AI-generated financial analysis | IBM Granite |
| 6 | AI investment recommendation (BUY/HOLD/SELL) | IBM Granite |
| 7 | Generate & download PDF report | ReportLab |

---

## 📁 Project Structure

```
investment_agent/
│
├── app.py                # Main Streamlit application
├── stock_data.py         # yfinance data fetching & indicator calculations
├── ai_analysis.py        # IBM watsonx.ai Granite integration
├── report_generator.py   # PDF report generation
├── utils.py              # Shared helper functions
├── requirements.txt      # Python dependencies
├── .env.example          # Environment variable template
├── README.md             # This file
└── sample_output/        # Store sample screenshots / reports
```

---

## ⚙️ Setup Instructions

### 1. Clone / Download the project

```bash
cd investment_agent
```

### 2. Create a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

> **Optional – chart export to PNG** (needed for PDF charts):
> ```bash
> pip install kaleido
> ```

### 4. Configure IBM watsonx.ai credentials

Copy the example file and fill in your credentials:

```bash
cp .env.example .env
```

Edit `.env`:

```
WATSONX_API_KEY      = your_ibm_cloud_api_key
WATSONX_URL          = https://us-south.ml.cloud.ibm.com
WATSONX_PROJECT_ID   = your_watsonx_project_id
```

#### How to get the credentials

| Credential | Where to find it |
|------------|-----------------|
| `WATSONX_API_KEY` | IBM Cloud → **Manage → Access → API Keys** |
| `WATSONX_URL` | watsonx.ai dashboard (region-specific URL) |
| `WATSONX_PROJECT_ID` | watsonx.ai → **Projects** → your project → **Manage → General** |

### 5. Run the application

```bash
streamlit run app.py
```

Open **http://localhost:8501** in your browser.

---

## 🖥️ Usage

1. Enter a **Company Name** (e.g., `Apple Inc.`)
2. Enter the **Stock Symbol** (e.g., `AAPL`, `TCS.NS`, `INFY.NS`)
3. Select a **Historical Period** (default: 1 Year)
4. Click **🚀 Analyze**
5. Watch the agent execute all 7 steps sequentially
6. Download the **PDF Report**

### Example stock symbols

| Company | Symbol |
|---------|--------|
| Apple Inc. | `AAPL` |
| Microsoft | `MSFT` |
| Tata Consultancy Services | `TCS.NS` |
| Infosys | `INFY.NS` |
| Reliance Industries | `RELIANCE.NS` |
| Tesla | `TSLA` |

---

## 🤖 IBM Granite Prompt Structure

The application sends the following structured prompt to IBM Granite:

```
Company Name   : Apple Inc.
Stock Price    : $185.20
Market Cap     : 2.85T
P/E Ratio      : 28.5
EPS            : 6.50
Dividend Yield : 0.55%
52 Week High   : $199.62
52 Week Low    : $164.08
Price Trend    : 📈 Strong Uptrend
% Change Today : +1.25%

Analyze this company and provide:
1. Financial Summary
2. Strengths
3. Weaknesses
4. Risks
5. Investment Recommendation
6. Conclusion
```

---

## 📦 Dependencies

| Package | Purpose |
|---------|---------|
| `streamlit` | Web UI framework |
| `yfinance` | Stock data from Yahoo Finance |
| `pandas` | Data processing |
| `plotly` | Interactive charts |
| `ibm-watsonx-ai` | IBM Granite API client |
| `reportlab` | PDF report generation |
| `python-dotenv` | Environment variable loading |

---

## ⚠️ Disclaimer

This application is built for **educational and demonstration purposes only**.  
It does not constitute financial advice. Always consult a qualified financial advisor before making investment decisions.

---

## 👨‍🏫 FDP Presentation Tips

1. **Start with the demo** — show the live app first (5 min)
2. **Walk through the code** — one file at a time (7 min)
3. **Highlight the AI prompt** in `ai_analysis.py` — show how structured prompting works
4. **Q&A** (3 min)

---

*Powered by IBM watsonx.ai Granite · Built for Faculty Development Program*
