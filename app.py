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
        mask_today = df["Date"] == today
        today_df = df[mask_today].copy()
        mask_prev = df["Date"] < today
        prev_df = df[mask_prev]
        if today_df.empty or prev_df.empty:
            continue
        prev_last = prev_df["Date"].iloc[-1]
        mask_prevday = prev_df["Date"] == prev_last
        prev_day = prev_df[mask_prevday]
        prev_close = float(prev_df["Close"].iloc[-1])
        prev_high = float(prev_day["High"].max())
        prev_low = float(prev_day["Low"].min())
        prev_vol = int(prev_day["Volume"].sum())
        open_p = float(today_df["Open"].iloc[0])
        curr = float(today_df["Close"].iloc[-1])
        vol = int(today_df["Volume"].sum())
        change = ((curr - open_p) / open_p) * 100
        gap = ((open_p - prev_close) / prev_close) * 100
        orb_df = today_df.head(3)
        orb_high = float(orb_df["High"].max())
        orb_low = float(orb_df["Low"].min())
        orb_status = "Inside"
        if curr > orb_high:
            orb_status = "ORB UP"
        elif curr < orb_low:
            orb_status = "ORB DOWN"
        pdh_status = ""
        if curr > prev_high:
            pdh_status = "PDH BREAK"
        elif curr < prev_low:
            pdh_status = "PDL BREAK"
        vol_ratio = vol / (prev_vol + 1)
        if vol_ratio >= 2.5:
            vol_txt = str(round(vol_ratio, 1)) + "x HOT"
        elif vol_ratio >= 1.5:
            vol_txt = str(round(vol_ratio, 1)) + "x GOOD"
        elif vol_ratio >= 1.0:
            vol_txt = str(round(vol_ratio, 1)) + "x"
        else:
            vol_txt = str(round(vol_ratio, 1)) + "x LOW"
        first = today_df.iloc[0]
        if float(first["Close"]) > float(first["Open"]):
            first_txt = "Green"
        elif float(first["Close"]) < float(first["Open"]):
            first_txt = "Red"
        else:
            first_txt = "Doji"
        rsi_s = calc_rsi(today_df["Close"])
        rsi = float(rsi_s.iloc[-1])
        if pd.isna(rsi):
            rsi = 50
        data_list.append({
            "Symbol": name,
            "Price": round(curr, 2),
            "Change %": round(change, 2),
            "Gap %": round(gap, 2),
            "ORB": orb_status,
            "PDH": pdh_status,
            "Vol Spike": vol_txt,
            "VolRatio": round(vol_ratio, 2),
            "1st Candle": first_txt,
            "RSI": round(rsi, 1),
            "Volume": vol,
            "PrevHigh": round(prev_high, 2),
            "PrevLow": round(prev_low, 2),
           
