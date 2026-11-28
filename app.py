import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import streamlit.components.v1 as components
from streamlit_autorefresh import st_autorefresh

st.set_page_config(page_title="NSE Scanner PRO - Aaj Ka Paisa Kahan Hai?", layout="wide", page_icon="🔥")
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
<div style="background: linear-gradient(90deg, #ff512f, #dd2476); padding: 22px; border-radius: 15px; display:flex; justify-content:space-between; align-items:center;">
<div>
<div style="font-size:30px; font-weight:900; color:white;">🔥 NSE SCANNER <span style="color:#ffe600;">PRO MAX</span></div>
<div style="color:white; font-size:14px; margin-top:4px; font-weight:600;">Aaj Ka Paisa Kahan Hai? • ORB Breakout • VWAP • Smart SL & Target</div>
<div style="color:#ffdce5; font-size:12px; margin-top:2px;">Har 60 Second Me Auto Update • Intraday Traders Ke Liye Bana Hai</div>
</div>
<div style="text-align:right; color:white; background: rgba(0,0,0,0.3); padding: 10px 16px; border-radius: 12px;">
<div style="font-size:11px; letter-spacing:1px;">MARKET STATUS</div>
<div style="font-size:20px; font-weight:800; color:#00ff88;">● LIVE</div>
</div>
</div>
""", unsafe_allow_html=True)
st.write("")

st.sidebar.markdown("### ⚙️ Apna Paisa Set Karo")
capital = st.sidebar.number_input("Total Capital Rs", value=50000, step=5000)
risk_pct = st.sidebar.slider("Ek Trade me Risk %", 0.5, 2.0, 1.0)
risk_money = capital * risk_pct / 100
st.sidebar.success("✅ Max Loss / Trade: " + str(round(risk_money, 0)) + " Rs")
st.sidebar.markdown("---")
st.sidebar.markdown("### 🧠 Hamari Strategy Kya Hai?")
st.sidebar.markdown("🔥 **ORB 15 Min** - Pehle 15 min ka High-Low tuta toh entry")
st.sidebar.markdown("📍 **VWAP** - VWAP ke upar BUY, neeche SELL")
st.sidebar.markdown("💥 **PDH / PDL** - Kal ka High-Low tuta toh bada move")
st.sidebar.markdown("🛡️ **SL** - Swing Low + ATR se safe SL")
st.sidebar.markdown("🎯 **Target** - ATR + Fib 1.618 se smart target")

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
stocks
