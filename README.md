# Stock Market Analyst Chatbot — Streamlit

A basic stock analysis dashboard with a local rule-based Q&A chatbot. It requires no OpenAI key and no paid LLM service.

## Features
- Fetch historical stock prices using `yfinance`
- Supports NSE examples such as `RELIANCE.NS`, `TCS.NS`, `INFY.NS`, plus US tickers such as `AAPL`
- Price and volume charts
- 20-day and 50-day simple moving averages
- Period return, highest/lowest close and historical volatility
- Local chatbot for common questions
- Download historical data as CSV
- Included synthetic sample stock dataset for testing without a live ticker

## Local setup (Windows)

Install Python 3.10+ and extract this ZIP. Open a terminal in the project folder:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

Open the URL Streamlit prints, normally `http://localhost:8501`.

## Local setup (macOS / Linux)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Google Colab setup

Upload `stock_market_analyst_streamlit.zip` in a new Colab notebook:

```python
from google.colab import files
uploaded = files.upload()

import zipfile
with zipfile.ZipFile("stock_market_analyst_streamlit.zip") as z:
    z.extractall("/content")

%cd /content/stock_market_analyst_streamlit
!pip install -q -r requirements.txt
```

Start Streamlit with a temporary public tunnel:

```python
!pip install -q pyngrok
from pyngrok import ngrok

# Get an ngrok auth token from your ngrok account.
ngrok.set_auth_token("YOUR_NGROK_AUTH_TOKEN")
public_url = ngrok.connect(8501)
print("Open the app here:", public_url)

!streamlit run app.py --server.port 8501 --server.address 0.0.0.0 --server.headless true > /content/streamlit.log 2>&1 &
```

The ngrok URL is public to anyone who has it. Do not use confidential information in a public demo.

## Included sample data

`data/sample_stock_data.csv` contains synthetic illustrative OHLCV data (date, open, high, low, close, volume). In the sidebar, tick **Use included sample dataset** to run the dashboard without fetching live data.

## Chatbot examples
- What is the latest price?
- How has the stock performed?
- What was the highest closing price?
- What was the lowest closing price?
- What is the historical volatility?
- What is the average price?

## Notes and limitations
- `yfinance` is an unofficial interface to Yahoo Finance data. Data availability, ticker coverage, delays and rate limits are controlled by the provider.
- `.NS` is commonly used for NSE tickers; confirm the exact ticker symbol.
- The local chatbot is rule-based, not a generative AI model. It recognises a set of common question patterns and calculates answers from the loaded dataset.
- Historical performance and volatility are not predictions and are not investment advice.
