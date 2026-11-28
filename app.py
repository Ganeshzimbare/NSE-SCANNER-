import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import streamlit.components.v1 as components
from streamlit_autorefresh import st_autorefresh

st.set_page_config(page_title="NSE Scanner PRO MAX", layout="wide")
st_autorefresh(interval=60 * 1000, key="refresh")
st.title("NSE Intraday Scanner - PRO MAX - SAB KUCH")
st.caption("LIVE - Auto Refresh 60 sec | SL = Swing + ATR | Target = ATR + Resistance + Fib")

st.sidebar.markdown("### Paisa Setting")
capital = st.sidebar.number_input("Total Capital Rs", value=50000, step=5000)
risk_pct = st.sidebar.slider("Ek Trade me Risk %", 0.5, 2.0, 1.0)
risk_money = capital * risk_pct / 100
st.sidebar.info("Ek trade me max loss: " + str(round(risk_money, 0)) + " Rs")

nifty_df = yf.download("^NSEI", period="2d", interval="5m", progress=False, auto_adjust=False)
nifty_trend = "SIDEWAYS"
nifty_ch = 0
if not nifty_df.empty:
    if isinstance(nifty_df.columns, pd.MultiIndex):
        nifty_df.columns = nifty_df.columns.get_level_values(0)
    nifty_df = nifty_df.reset_index()
    nifty_df["Date"] = pd.to_datetime(nifty_df["Datetime"]).dt.date
    n_today = nifty_df["Date"].iloc[-1]
    n_today_df = nifty_df[nifty_df["Date"] == n_today]
    n_open = float(n_today_df["Open"].iloc[0])
    n_curr = float(n_today_df["Close"].iloc[-1])
    n_vwap = (n_today_df["Close"] * n_today_df["Volume"]).cumsum() / n_today_df["Volume"].cumsum()
    n_vwap_val = float(n_vwap.iloc[-1])
    nifty_ch = ((n_curr - n_open) / n_open) * 100
    if n_curr > n_vwap_val and nifty_ch > 0.2:
        nifty_trend = "UP - Sirf BUY lo"
    elif n_curr < n_vwap_val and nifty_ch < -0.2:
        nifty_trend = "DOWN - Sirf SELL lo"
    else:
        nifty_trend = "SIDEWAYS - Chhota trade lo"
    if "UP" in nifty_trend:
        st.success("NIFTY 50: " + str(round(n_curr, 1)) + " (" + str(round(nifty_ch, 2)) + "%) | Trend: " + nifty_trend)
    elif "DOWN" in nifty_trend:
        st.error("NIFTY 50: " + str(round(n_curr, 1)) + " (" + str(round(nifty_ch, 2)) + "%) | Trend: " + nifty_trend)
    else:
        st.warning("NIFTY 50: " + str(round(n_curr, 1)) + " (" + str(round(nifty_ch, 2)) + "%) | Trend: " + nifty_trend)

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
