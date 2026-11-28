import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import streamlit.components.v1 as components
from streamlit_autorefresh import st_autorefresh

st.set_page_config(page_title="NSE Scanner PRO", layout="wide", page_icon="🔥")
st_autorefresh(interval=60 * 1000, key="refresh")

st.markdown("""
<style>
.main { background-color: #0e1117; }
h1, h2, h3, h4 { color: white !important; }
div[data-testid="stMetric"] { background-color: #1a1e2a; border: 1px solid #2a2f3f; padding: 15px; border-radius: 12px; }
div[data-testid="stMetricLabel"] { color: #9aa4b2 !important; font-size: 13px; }
div[data-testid="stMetricValue"] { color: white !important; font-size: 22px; font-weight: 700; }
section[data-testid="stSidebar"] { background-color: #131722; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div style="background: linear-gradient(90deg, #ff512f, #dd2476); padding: 22px; border-radius: 15px;">
<div style="font-size:30px; font-weight:900; color:white;">🔥 NSE SCANNER PRO MAX</div>
<div style="color:white; font-size:14px; margin-top:4px; font-weight:600;">Aaj Ka Paisa Kahan Hai? ORB Breakout VWAP Smart SL Target</div>
</div>
""", unsafe_allow_html=True)
st.write("")

st.sidebar.markdown("### Apna Paisa Set Karo")
capital = st.sidebar.number_input("Total Capital Rs", value=50000, step=5000)
risk_pct = st.sidebar.slider("Ek Trade me Risk %", 0.5, 2.0, 1.0)
risk_money = capital * risk_pct / 100
st.sidebar.success("Max Loss / Trade: " + str(round(risk_money, 0)) + " Rs")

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
    gain = delta.where(delta > 0, 0).rolling(period).mean()
    loss = -delta.where(delta < 0, 0).rolling(period).mean()
    rs = gain / (loss + 0.000000001)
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
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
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
    upper_wick = hi0 - max(o0, cl0)
    lower_wick = min(o0, cl0) - lo0
    if cl0 > o1 and o0 < cl1 and cl0 > o1 and body0 > body1:
        return "Bullish Engulfing - Tez Wala"
    if cl0 < o1 and o0 > cl1 and cl0 < o1 and body0 > body1:
        return "Bearish Engulfing - Girne Wala"
    if lower_wick > body0 * 2 and upper_wick < body0 * 0.5 and cl0 > o0:
        return "Hammer - Neeche Se Uthane Wala"
    if upper_wick > body0 * 2 and lower_wick < body0 * 0.5 and cl0 < o0:
        return "Shooting Star - Upar Se Girane Wala"
    if body0 < rng0 * 0.15:
        return "Doji - Market Confuse Hai"
    if cl0 > o0 and cl1 > float(c1["Open"]) and cl0 > cl1:
        return "Momentum UP - Lagatar Green"
    if cl0 < o0 and cl1 < float(c1
