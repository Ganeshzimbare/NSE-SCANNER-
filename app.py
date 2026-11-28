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

# Auto Refresh Toggle - Working
auto = st.sidebar.checkbox("Auto Refresh (60s)", value=True)
if auto:
    st_autorefresh(interval=60*1000, key="refresh")

st.markdown(
    """
    <style>
    .main { background-color: #0F172A; }
    h1, h2, h3 { color: white !important; }
    div[data-testid="stMetric"] {
        background-color: #1E293B;
        border: 1px solid #334155;
        padding: 14px;
        border-radius: 10px;
    }
    div[data-testid="stMetricLabel"] {
        color: #94A3B8 !important;
    }
    div[data-testid="stMetricValue"] {
        color: white !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)

st.markdown("## 📈 NSE Intraday Scanner")
st.markdown(
    "ORB Breakout | VWAP | Pivot Levels | RSI | MACD | Volume"
)
st.markdown("Top 30 Liquid Stocks | Auto Refresh 60s")
st.write("")

if "watchlist" not in st.session_state:
    st.session_state.watchlist = []

# Sidebar - Working Risk Calculator
st.sidebar.markdown("### Risk Management")
capital = st.sidebar.number_input(
    "Capital (Rs)",
    value=50000,
    step=5000
)
risk_pct = st.sidebar.slider(
    "Risk Per Trade (%)",
    0.5,
    2.0,
    1.0
)
risk_money = capital * risk_pct / 100
st.sidebar.info(
    "Max Loss / Trade: Rs " + str(round(risk_money))
)
if st.sidebar.button("Refresh Data"):
    st.cache_data.clear()
    st.rerun()

st.sidebar.markdown("---")
st.sidebar.markdown("### Strategy")
st.sidebar.markdown("- 15 Min Opening Range
