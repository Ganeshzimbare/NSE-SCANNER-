import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import streamlit.components.v1 as components
from streamlit_autorefresh import st_autorefresh
st.set_page_config(page_title="NSE Intraday Scanner", layout="wide", page_icon="📈")
auto = st.sidebar.checkbox("Auto Refresh", value=True)
if auto:
    st_autorefresh(interval=60*1000, key="refresh")
st.markdown("## NSE Intraday Scanner")
st.markdown("ORB | VWAP | Pivot | RSI | MACD | Volume")
st.markdown("Top 30 Stocks | Auto Refresh 60s")
st.write("")
if "watchlist" not in st.session_state:
    st.session_state.watchlist = []
st.sidebar.markdown("### Risk Management")
capital = st.sidebar.number_input("Capital Rs", value=50000, step=5000)
risk_pct = st.sidebar.slider("Risk Per Trade", 0.5, 2.0, 1.0)
risk_money = capital * risk_pct / 100
st.sidebar.info("Max Loss: Rs " + str(round(risk_money)))
if st.sidebar.button("Refresh Data"):
    st.cache_data.clear()
    st.rerun()
st.sidebar.markdown("### Strategy")
st.sidebar.write("15 Min Opening Range")
st.sidebar.write("VWAP Trend Filter")
st.sidebar.write("PDH PDL Breakout")
st.sidebar.write("Pivot Points")
st.sidebar.write("ATR Based SL Target")
names_txt = """
RELIANCE
HDFCBANK
ICICIBANK
INFY
TCS
BHARTIARTL
LT
ITC
SBIN
KOTAKBANK
AXISBANK
BAJFINANCE
MARUTI
SUNPHARMA
TITAN
TATAMOTORS
TATASTEEL
ONGC
NTPC
POWERGRID
HINDALCO
JSWSTEEL
HCLTECH
TECHM
BEL
TRENT
ULTRACEMCO
COALINDIA
CIPLA
"""
names_list = names_txt.split()
stocks_list = []
for nm in names_list:
    sym = nm + ".NS"
    if nm == "M&M":
        sym = "M&M.NS"
    stocks_list.append([nm, sym])
def calc_rsi(series, period=14):
    delta = series.diff()
    up = delta.where(delta > 0, 0)
    up = up.rolling(period).mean()
    down = delta.where(delta < 0, 0)
    down = -down.rolling(period).mean()
    rs = up / (down + 0.000001)
    out = 100 - 100 / (1 + rs)
    return out
def calc_atr(df, period=14):
    h = df["High"]
    l = df["Low"]
    c = df["Close"]
    pc = c.shift(1)
    t1 = h - l
    t2 = abs(h - pc)
    t3 = abs(l - pc)
    tr = pd.concat([t1, t2, t3], axis=1)
    tr = tr.max(axis=1)
    return tr.rolling(period).mean()
def calc_macd(series):
    e12 = series.ewm(span=12).mean()
    e26 = series.ewm(span=26).mean()
    macd = e12 - e26
    sig = macd.ewm(span=9).mean()
    return macd, sig
def calc_pivots(high, low, close):
    piv = (high + low + close) / 3
    r1 = 2 * piv - low
    s1 = 2 * piv - high
    r2 = piv + (high - low)
    s2 = piv - (high - low)
    return piv, r1, s1, r2, s2
@st.cache_data(ttl=60)
def load_all():
    tickers = []
    for x in stocks_list:
        tickers.append(x[1])
    tick_str = " ".join(tickers)
    data = yf.download(tick_str, period="2d", interval="5m", group_by="ticker", progress=False, auto_adjust=False, threads=True)
    return data
@st.cache_data(ttl=60)
def load_nifty():
    data = yf.download("^NSEI", period="2d", interval="5m", progress=False, auto_adjust=False)
    return data
nifty_df = load_nifty()
nifty_trend = "Neutral"
nifty_ch = 0
n_curr = 0
n_vwap_val = 0
if not nifty_df.empty:
    if isinstance(nifty_df.columns, pd.MultiIndex):
        nifty_df.columns = nifty_df.columns.get_level_values(0)
    nifty_df = nifty_df.reset_index()
    nifty_df["Date"] = pd.to_datetime(nifty_df["Datetime"]).dt.date
    n_today = nifty_df["Date"].iloc[-1]
    n_today_df = nifty_df[nifty_df["Date"] == n_today]
    n_open = float(n_today_df["Open"].iloc[0])
    n_curr = float(n_today_df["Close"].iloc[-1])
    nv = n_today_df["Close"] * n_today_df["Volume"]
    nv_sum = float(nv.cumsum().iloc[-1])
    vol_sum = float(n_today_df["Volume"].cumsum().iloc[-1])
    n_vwap_val = n_curr
    if vol_sum != 0:
        n_vwap_val = nv_sum / vol_sum
    nifty_ch = (n_curr - n_open) / (n_open + 0.000001) * 100
    if n_curr > n_vwap_val and nifty_ch > 0.2:
        nifty_trend = "Bullish"
    if n_curr < n_vwap_val and nifty_ch < -0.2:
        nifty_trend = "Bearish"
    if n_curr >= n_vwap_val and n
