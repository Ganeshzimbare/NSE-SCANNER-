import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import streamlit.components.v1 as components
from streamlit_autorefresh import st_autorefresh

st.set_page_config(
    page_title="NSE Scanner PRO",
    layout="wide",
    page_icon="🔥"
)
st_autorefresh(interval=60*1000, key="refresh")

st.markdown("## 🔥 NSE SCANNER PRO MAX")
st.markdown("Aaj Ka Paisa Kahan Hai? ORB + VWAP + SL + Target")
st.write("")

st.sidebar.markdown("### Apna Paisa Set Karo")
capital = st.sidebar.number_input(
    "Total Capital Rs",
    value=50000,
    step=5000
)
risk_pct = st.sidebar.slider(
    "Ek Trade me Risk %",
    0.5,
    2.0,
    1.0
)
risk_money = capital * risk_pct / 100
st.sidebar.success(
    "Max Loss: " + str(round(risk_money, 0)) + " Rs"
)

stocks_list = []
stocks_list.append(["RELIANCE", "RELIANCE.NS"])
stocks_list.append(["HDFCBANK", "HDFCBANK.NS"])
stocks_list.append(["ICICIBANK", "ICICIBANK.NS"])
stocks_list.append(["INFY", "INFY.NS"])
stocks_list.append(["TCS", "TCS.NS"])
stocks_list.append(["BHARTIARTL", "BHARTIARTL.NS"])
stocks_list.append(["LT", "LT.NS"])
stocks_list.append(["ITC", "ITC.NS"])
stocks_list.append(["SBIN", "SBIN.NS"])
stocks_list.append(["KOTAKBANK", "KOTAKBANK.NS"])
stocks_list.append(["AXISBANK", "AXISBANK.NS"])
stocks_list.append(["BAJFINANCE", "BAJFINANCE.NS"])
stocks_list.append(["MARUTI", "MARUTI.NS"])
stocks_list.append(["M&M", "M&M.NS"])
stocks_list.append(["SUNPHARMA", "SUNPHARMA.NS"])
stocks_list.append(["TITAN", "TITAN.NS"])
stocks_list.append(["TATAMOTORS", "TATAMOTORS.NS"])
stocks_list.append(["TATASTEEL", "TATASTEEL.NS"])
stocks_list.append(["ONGC", "ONGC.NS"])
stocks_list.append(["ADANIENT", "ADANIENT.NS"])
stocks_list.append(["NTPC", "NTPC.NS"])
stocks_list.append(["POWERGRID", "POWERGRID.NS"])
stocks_list.append(["HINDALCO", "HINDALCO.NS"])
stocks_list.append(["JSWSTEEL", "JSWSTEEL.NS"])
stocks_list.append(["TATACONSUM", "TATACONSUM.NS"])
stocks_list.append(["HCLTECH", "HCLTECH.NS"])
stocks_list.append(["TECHM", "TECHM.NS"])
stocks_list.append(["WIPRO", "WIPRO.NS"])
stocks_list.append(["BEL", "BEL.NS"])
stocks_list.append(["TRENT", "TRENT.NS"])
stocks_list.append(["ASIANPAINT", "ASIANPAINT.NS"])
stocks_list.append(["ULTRACEMCO", "ULTRACEMCO.NS"])
stocks_list.append(["COALINDIA", "COALINDIA.NS"])
stocks_list.append(["BPCL", "BPCL.NS"])
stocks_list.append(["CIPLA", "CIPLA.NS"])
stocks_list.append(["GRASIM", "GRASIM.NS"])
stocks_list.append(["ADANIPORTS", "ADANIPORTS.NS"])
stocks_list.append(["SUZLON", "SUZLON.NS"])
stocks_list.append(["YESBANK", "YESBANK.NS"])
stocks_list.append(["IRFC", "IRFC.NS"])
stocks_list.append(["RVNL", "RVNL.NS"])
stocks_list.append(["IREDA", "IREDA.NS"])
stocks_list.append(["IDEA", "IDEA.NS"])
stocks_list.append(["VEDL", "VEDL.NS"])
stocks_list.append(["JIOFIN", "JIOFIN.NS"])
stocks_list.append(["ZOMATO", "ETERNAL.NS"])
stocks_list.append(["PAYTM", "PAYTM.NS"])

def calc_rsi(series, period=14):
    delta = series.diff()
    gain = delta.where(delta > 0, 0)
    gain = gain.rolling(period).mean()
    loss = delta.where(delta < 0, 0)
    loss = -loss.rolling(period).mean()
    rs = gain / (loss + 0.000001)
    rsi_val = 100 - 100 / (1 + rs)
    return rsi_val

def calc_atr(df, period=14):
    h = df["High"]
    l = df["Low"]
    c = df["Close"]
    prev_c = c.shift(1)
    tr1 = h - l
    tr2 = abs(h - prev_c)
    tr3 = abs(l - prev_c)
    tr = pd.concat([tr1, tr2, tr3], axis=1)
    tr = tr.max(axis=1)
    return tr.rolling(period).mean()

def get_pattern(df):
    if len(df) < 3:
        return "No Pattern"
    c0 = df.iloc[-1]
    c1 = df.iloc[-2]
    o0 = float(c0["Open"])
    cl0 = float(c0["Close"])
    hi0 = float(c0["High"])
    lo0 = float(c0["Low"])
    o1 = float(c1["Open"])
    cl1 = float(c1["Close"])
    body0 = abs(cl0 - o0)
    body1 = abs(cl1 - o1)
    rng0 = hi0 - lo0
    if rng0 == 0:
        return "No Pattern"
    up_wick = hi0 - max(o0, cl0)
    low_wick = min(o0, cl0) - lo0
    if cl0 > o1 and o0 < cl1:
        if body0 > body1:
            return "Bullish Engulfing"
    if cl0 < o1 and o0 > cl1:
        if body0 > body1:
            return "Bearish Engulfing"
    if low_wick > body0 * 2:
        if up_wick < body0 * 0.5:
            if cl0 > o0:
                return "Hammer"
    if up_wick > body0 * 2:
        if low_wick < body0 * 0.5:
            if cl0 < o0:
                return "Shooting Star"
    if body0 < rng0 * 0.15:
        return "Doji"
    if cl0 > o0 and cl1 > o1:
        if cl0 > cl1:
            return "Momentum UP"
    if cl0 < o0 and cl1 < o1:
        if cl0 < cl1:
            return "Momentum DOWN"
    return "No Clear Pattern"

nifty_df = yf.download(
    "^NSEI",
    period="2d",
    interval="5m",
    progress=False,
    auto_adjust=False
)
nifty_trend = "SIDEWAYS"
nifty_ch = 0
n_curr = 0
if not nifty_df.empty:
    if isinstance(nifty_df.columns, pd.MultiIndex):
        nifty_df.columns = nifty_df.columns.get_level_values(0)
    nifty_df = nifty_df.reset_index()
    nifty_df["Date"] = pd.to_datetime(nifty_df["Datetime"]).dt.date
    n_today = nifty_df["Date"].iloc[-1]
    n_today_df = nifty_df[nifty_df["Date"] == n_today]
    n_open = float(n_today_df["Open"].iloc[0])
    n_curr = float(n_today_df["Close"].iloc[-1])
    n_vwap = n_today_df["Close"] * n_today_df["Volume"]
    n_vwap = n_vwap.cumsum()
    n_vol = n_today_df["Volume"].cumsum()
    n_vwap_val = float(n_vwap.iloc[-1] / n_vol.iloc[-1])
    nifty_ch = (n_curr - n_open) / n_open * 100
    if n_curr > n_vwap_val and nifty_ch > 0.2:
        nifty_trend = "UP - Sirf BUY lo"
    elif n_curr < n_vwap_val and nifty_ch < -0.2:
        nifty_trend = "DOWN - Sirf SELL lo"
    else:
        nifty_trend = "SIDEWAYS"

st.markdown("### Market Ka Baap - NIFTY")
nc1, nc2, nc3, nc4 = st.columns(4)
nc1.metric("NIFTY 50", round(n_curr, 1))
nc2.metric("NIFTY MOOD", nifty_trend)
nc3.metric("CAPITAL", "Rs " + str(capital))
nc4.metric("RISK", "Rs " + str(round(risk_money, 0)))

st.divider()
st.markdown("### Pehle Ye Dekho - Hero Stock")
all_names = []
for x in stocks_list:
    all_names.append(x[0])
sel = st.selectbox("Apna Stock Chuno", all_names, index=0)
sel_symbol = ""
for x in stocks_list:
    if x[0] == sel:
        sel_symbol = x[1]

d = yf.download(
    sel_symbol,
    period="5d",
    interval="5m",
    progress=False,
    auto_adjust=False
)
if isinstance(d.columns, pd.MultiIndex):
    d.columns = d.columns.get_level_values(0)
d = d.reset_index()
d["Date"] = pd.to_datetime(d["Datetime"]).dt.date
today = d["Date"].iloc[-1]
mask_today2 = d["Date"] == today
today_df = d[mask_today2].copy()
mask_prev2 = d["Date"] < today
prev_df = d[mask_prev2]
prev_last2 = prev_df["Date"].iloc[-1]
mask_prevday2 = prev_df["Date"] == prev_last2
prev_day2 = prev_df[mask_prevday2]
prev_high = float(prev_day2["High"].max())
prev_low = float(prev_day2["Low"].min())
prev_close = float(prev_df["Close"].iloc[-1])
prev_vol = int(prev_day2["Volume"].sum())
curr_vol = int(today_df["Volume"].sum())
vol_ratio = curr_vol / (prev_vol + 1)
today_df["VWAP"] = today_df["Close"] * today_df["Volume"]
today_df["VWAP"] = today_df["VWAP"].cumsum()
today_df["VWAP"] = today_df["VWAP"] / today_df["Volume"].cumsum()
today_df["RSI"] = calc_rsi(today_df["Close"])
