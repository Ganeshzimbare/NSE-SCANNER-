import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from streamlit_autorefresh import st_autorefresh
import datetime

st.set_page_config(page_title="NSE Scanner PRO MAX", layout="wide", initial_sidebar_state="collapsed")
st_autorefresh(interval=60 * 1000, key="refresh")

st.markdown("""
<style>
.block-container { padding-top: 1rem; padding-bottom: 1rem; }
h1 { font-size: 26px !important; }
[data-testid="stMetric"] { background: #1a1a1a; border-radius: 12px; padding: 10px; border: 1px solid #333; }
</style>
""", unsafe_allow_html=True)

st.title("NSE Intraday Scanner - PRO MAX")
st.caption(f"LIVE - Last Update: {datetime.datetime.now().strftime('%H:%M:%S')}")

stocks = {
"RELIANCE": "RELIANCE.NS",
"HDFCBANK": "HDFCBANK.NS",
"ICICIBANK": "ICICIBANK.NS",
"INFY": "INFY.NS",
"TCS": "TCS.NS",
"BHARTIARTL": "BHARTIARTL.NS",
"LT": "LT.NS",
"ITC": "ITC.NS",
"SBIN": "SBIN.NS",
"KOTAKBANK": "KOTAKBANK.NS",
"AXISBANK": "AXISBANK.NS",
"BAJFINANCE": "BAJFINANCE.NS",
"MARUTI": "MARUTI.NS",
"M&M": "M&M.NS",
"SUNPHARMA": "SUNPHARMA.NS",
"TITAN": "TITAN.NS",
"TATAMOTORS": "TATAMOTORS.NS",
"TATASTEEL": "TATASTEEL.NS",
"ONGC": "ONGC.NS",
"ADANIENT": "ADANIENT.NS",
"NTPC": "NTPC.NS",
"POWERGRID": "POWERGRID.NS",
"HINDALCO": "HINDALCO.NS",
"JSWSTEEL": "JSWSTEEL.NS",
"TATACONSUM": "TATACONSUM.NS",
"HCLTECH": "HCLTECH.NS",
"TECHM": "TECHM.NS",
"WIPRO": "WIPRO.NS",
"BEL": "BEL.NS",
"TRENT": "TRENT.NS",
"ASIANPAINT": "ASIANPAINT.NS",
"ULTRACEMCO": "ULTRACEMCO.NS",
"COALINDIA": "COALINDIA.NS",
"BPCL": "BPCL.NS",
"CIPLA": "CIPLA.NS",
"GRASIM": "GRASIM.NS",
"ADANIPORTS": "ADANIPORTS.NS",
"SUZLON": "SUZLON.NS",
"YESBANK": "YESBANK.NS",
"IRFC": "IRFC.NS",
"RVNL": "RVNL.NS",
"IREDA": "IREDA.NS",
"IDEA": "IDEA.NS",
"VEDL": "VEDL.NS",
"JIOFIN": "JIOFIN.NS",
"ZOMATO": "ETERNAL.NS",
"PAYTM": "PAYTM.NS"
}

def calc_rsi(series, period=14):
    delta = series.diff()
    gain = delta.where(delta > 0, 0).rolling(period).mean()
    loss = -delta.where(delta < 0, 0).rolling(period).mean()
    rs = gain / (loss + 1e-9)
    return 100 - (100 / (1 + rs))

data_list = []
for name, symbol in stocks.items():
    try:
        df = yf.download(symbol, period="5d", interval="5m", progress=False, auto_adjust=False)
        if df.empty or len(df) < 10:
            continue
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        df = df.reset_index()
        df["Date"] = pd.to_datetime(df["Datetime"]).dt.date
        today = df["Date"].iloc[-1]
        today_df = df[df["Date"]
