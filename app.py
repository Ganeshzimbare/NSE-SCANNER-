import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import streamlit.components.v1 as components
from streamlit_autorefresh import st_autorefresh

st.set_page_config(
    page_title="NSE Intraday Scanner",
    layout="wide",
    page_icon="📈"
)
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
stocks_list.append(["NTPC", "NTPC.NS"])
stocks_list.append(["POWERGRID
