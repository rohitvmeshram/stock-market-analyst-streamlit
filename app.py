import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import yfinance as yf
from datetime import date, timedelta

st.set_page_config(page_title="Stock Market Analyst", page_icon="📈", layout="wide")
st.title("📈 Stock Market Analyst Chatbot")
st.caption("A beginner-friendly stock dashboard with a local, rule-based chatbot. No AI API key required.")

@st.cache_data(ttl=900)
def fetch_stock(ticker, period):
    frame = yf.download(ticker, period=period, interval="1d", auto_adjust=True, progress=False)
    if frame is None or frame.empty:
        return pd.DataFrame()
    if isinstance(frame.columns, pd.MultiIndex):
        frame.columns = frame.columns.get_level_values(0)
    frame = frame.reset_index()
    frame.columns = [str(c).lower().replace(" ", "_") for c in frame.columns]
    return frame

def read_sample():
    df = pd.read_csv("data/sample_stock_data.csv", parse_dates=["date"])
    return df

def prepare(df):
    df = df.copy()
    date_col = "date" if "date" in df.columns else df.columns[0]
    df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
    df = df.rename(columns={date_col: "date"})
    for col in ["open", "high", "low", "close", "volume"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=["date", "close"]).sort_values("date")
    return df

def metrics(df):
    first = float(df["close"].iloc[0])
    last = float(df["close"].iloc[-1])
    change = last - first
    pct = (change / first * 100) if first else 0
    high = float(df["close"].max())
    low = float(df["close"].min())
    avg_volume = float(df["volume"].mean()) if "volume" in df else 0
    return {"first": first, "last": last, "change": change, "pct": pct,
            "high": high, "low": low, "avg_volume": avg_volume}

def local_answer(question, df, ticker, m):
    q = question.lower()
    if any(k in q for k in ["trend", "direction", "performance", "return", "change"]):
        direction = "increased" if m["change"] >= 0 else "decreased"
        return (f"{ticker} {direction} by {abs(m['pct']):.2f}% over the displayed period "
                f"(from {m['first']:.2f} to {m['last']:.2f}).")
    if "highest" in q or "maximum" in q or "peak" in q:
        row = df.loc[df["close"].idxmax()]
        return f"The highest closing price in this dataset was {row['close']:.2f} on {row['date'].date()}."
    if "lowest" in q or "minimum" in q or "bottom" in q:
        row = df.loc[df["close"].idxmin()]
        return f"The lowest closing price in this dataset was {row['close']:.2f} on {row['date'].date()}."
    if "volume" in q:
        return f"Average daily trading volume in the displayed period was {m['avg_volume']:,.0f} shares."
    if "volatility" in q or "risk" in q:
        daily = df["close"].pct_change().dropna()
        vol = daily.std() * (252 ** 0.5) * 100 if len(daily) > 1 else 0
        return f"Approximate annualised historical volatility is {vol:.2f}%, calculated from daily close-to-close returns. This is a historical measure, not a prediction."
    if "moving average" in q or "sma" in q or "average price" in q:
        sma20 = df["close"].tail(20).mean()
        return f"The average closing price over the latest {min(20, len(df))} observations is {sma20:.2f}."
    if "price" in q or "close" in q or "current" in q or "latest" in q:
        return f"The latest available closing price in this dataset is {m['last']:.2f}."
    if "date" in q or "period" in q:
        return f"The displayed data runs from {df['date'].min().date()} to {df['date'].max().date()} ({len(df)} trading rows)."
    return ("I can answer basic questions about this dataset. Try asking about latest price, overall trend/return, "
            "highest close, lowest close, trading volume, 20-day average price, historical volatility, or date range.")

with st.sidebar:
    st.header("Data settings")
    ticker = st.text_input("Stock ticker", value="RELIANCE.NS").strip().upper()
    period = st.selectbox("History period", ["1mo", "3mo", "6mo", "1y", "2y", "5y"], index=3)
    st.caption("Examples: RELIANCE.NS, TCS.NS, INFY.NS, AAPL, MSFT")
    use_sample = st.checkbox("Use included sample dataset", value=False)
    st.caption("Live market data is retrieved from Yahoo Finance via yfinance. Availability and delays depend on the provider.")

if use_sample:
    raw = read_sample()
    display_ticker = "SAMPLE"
else:
    with st.spinner(f"Loading {ticker} price history..."):
        raw = fetch_stock(ticker, period)
    display_ticker = ticker

if raw.empty:
    st.error("No stock data was returned. Check the ticker, internet connection, or select the sample dataset.")
    st.stop()

df = prepare(raw)
if df.empty:
    st.error("The selected data does not contain valid date and closing-price values.")
    st.stop()

required = {"close"}
if not required.issubset(df.columns):
    st.error("Data must include a Close/close column.")
    st.stop()

m = metrics(df)
st.subheader(f"{display_ticker} market overview")
a, b, c, d = st.columns(4)
a.metric("Latest close", f"{m['last']:,.2f}")
b.metric("Period return", f"{m['pct']:.2f}%", delta=f"{m['change']:+,.2f}")
c.metric("Highest close", f"{m['high']:,.2f}")
d.metric("Lowest close", f"{m['low']:,.2f}")

tab1, tab2, tab3 = st.tabs(["Price chart", "Technical indicators", "Data"])
with tab1:
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df["date"], y=df["close"], mode="lines", name="Close"))
    fig.update_layout(title="Adjusted closing price", xaxis_title="Date", yaxis_title="Price", hovermode="x unified")
    st.plotly_chart(fig, use_container_width=True)
    if "volume" in df:
        vol_fig = go.Figure(go.Bar(x=df["date"], y=df["volume"], name="Volume"))
        vol_fig.update_layout(title="Daily trading volume", xaxis_title="Date", yaxis_title="Shares")
        st.plotly_chart(vol_fig, use_container_width=True)

with tab2:
    indicators = df[["date", "close"]].copy()
    indicators["SMA 20"] = indicators["close"].rolling(20).mean()
    indicators["SMA 50"] = indicators["close"].rolling(50).mean()
    fig2 = go.Figure()
    fig2.add_trace(go.Scatter(x=indicators["date"], y=indicators["close"], name="Close"))
    fig2.add_trace(go.Scatter(x=indicators["date"], y=indicators["SMA 20"], name="SMA 20"))
    fig2.add_trace(go.Scatter(x=indicators["date"], y=indicators["SMA 50"], name="SMA 50"))
    fig2.update_layout(title="Closing price with simple moving averages", xaxis_title="Date", yaxis_title="Price")
    st.plotly_chart(fig2, use_container_width=True)
    returns = df["close"].pct_change().dropna()
    st.write(f"Daily return standard deviation: **{returns.std() * 100:.2f}%**")
    st.write(f"Approx. annualised historical volatility: **{returns.std() * (252 ** 0.5) * 100:.2f}%**")

with tab3:
    st.dataframe(df, use_container_width=True)
    st.download_button("Download stock history CSV", df.to_csv(index=False).encode("utf-8"),
                       file_name=f"{display_ticker.lower()}_stock_history.csv", mime="text/csv")

st.divider()
st.subheader("💬 Ask the local stock analyst")
st.caption("This basic chatbot uses Python rules and calculations locally; it does not call an external AI model.")
examples = ["What is the latest price?", "How has the stock performed?", "What was the highest closing price?",
            "What was the lowest closing price?", "What is the historical volatility?", "What is the average price?"]
selected = st.selectbox("Example question", ["Choose a question..."] + examples)
question = st.chat_input("Ask about price, trend, volume, volatility, or moving averages...")
if selected != "Choose a question..." and st.button("Ask selected question"):
    question = selected

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if question:
    answer = local_answer(question, df, display_ticker, m)
    st.session_state.chat_history.append(("You", question))
    st.session_state.chat_history.append(("Analyst", answer))
for who, message in st.session_state.chat_history[-12:]:
    with st.chat_message("user" if who == "You" else "assistant"):
        st.write(message)

st.caption("Educational tool only. Historical prices and indicators do not predict future returns or constitute investment advice.")
