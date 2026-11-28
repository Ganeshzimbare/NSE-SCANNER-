import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import streamlit.components.v1 as components
from streamlit_autorefresh import st_autorefresh

st.set_page_config(page_title="NSE Scanner PRO", layout="wide", page_icon="📈")
st_autorefresh(interval=60 * 1000, key="refresh")

st.markdown("""
<style>
.main { background-color: #0e1117; }
h1, h2, h3, h4 { color: white !important; font-family: sans-serif; }
div[data-testid="stMetric"] { background-color: #1a1e2a; border: 1px solid #2a2f3f; padding: 15px; border-radius: 12px; }
div[data-testid="stMetricLabel"] { color: #9aa4b2 !important; font-size: 13px; }
div[data-testid="stMetricValue"] { color: white !important; font-size: 22px; font-weight: 700; }
.stDataFrame { border-radius: 12px; }
section[data-testid="stSidebar"] { background-color: #131722; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div style="background: linear-gradient(90deg, #0f2027, #203a43, #2c5364); padding: 20px; border-radius: 15px; display:flex; justify-content:space-between; align-items:center;">
<div>
<div style="font-size:28px; font-weight:800; color:white;">📈 NSE SCANNER <span style="color:#00e676;">PRO MAX</span></div>
<div style="color:#b0bec5; font-size:13px; margin-top:4px;">Intraday ORB • VWAP • PDH/PDL • Smart SL & Target • Live 60s Auto Refresh</div>
</div>
<div style="text-align:right; color:white;">
<div style="font-size:12px; color:#b0bec5;">LIVE MARKET</div>
<div style="font-size:18px; font-weight:700; color:#00e676;">● LIVE</div>
</div>
</div>
""", unsafe_allow_html=True)
st.write("")

st.sidebar.markdown("### ⚙️ Risk Setting")
capital = st.sidebar.number_input("Total Capital Rs", value=50000, step=5000)
risk_pct = st.sidebar.slider("Ek Trade me Risk %", 0.5, 2.0, 1.0)
risk_money = capital * risk_pct / 100
st.sidebar.success("Max Loss / Trade: " + str(round(risk_money, 0)) + " Rs")
st.sidebar.markdown("---")
st.sidebar.markdown("**Strategy:**")
st.sidebar.markdown("• ORB 15 Min Breakout")
st.sidebar.markdown("• VWAP Filter")
st.sidebar.markdown("• PDH / PDL Breakout")
st.sidebar.markdown("• SL = Swing + ATR")
st.sidebar.markdown("• Target = ATR + Fib 1.618")

nifty_df = yf.download("^NSEI", period="2d", interval="5m", progress=False, auto_adjust=False)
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
    n_vwap = (n_today_df["Close"] * n_today_df["Volume"]).cumsum() / n_today_df["Volume"].cumsum()
    n_vwap_val = float(n_vwap.iloc[-1])
    nifty_ch = ((n_curr - n_open) / n_open) * 100
    if n_curr > n_vwap_val and nifty_ch > 0.2:
        nifty_trend = "UP - Sirf BUY lo"
    elif n_curr < n_vwap_val and nifty_ch < -0.2:
        nifty_trend = "DOWN - Sirf SELL lo"
    else:
        nifty_trend = "SIDEWAYS - Chhota trade lo"

nc1, nc2, nc3, nc4 = st.columns(4)
nc1.metric("NIFTY 50", str(round(n_curr, 1)) + " (" + str(round(nifty_ch, 2)) + "%)")
nc2.metric("NIFTY TREND", nifty_trend)
nc3.metric("YOUR CAPITAL", "Rs " + str(capital))
nc4.metric("RISK / TRADE", "Rs " + str(round(risk_money, 0)))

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
    rs = gain / (loss + 1e-9)
    return 100 - (100 / (1 + rs))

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
        return "Bullish Engulfing"
    if cl0 < o1 and o0 > cl1 and cl0 < o1 and body0 > body1:
        return "Bearish Engulfing"
    if lower_wick > body0 * 2 and upper_wick < body0 * 0.5 and cl0 > o0:
        return "Hammer"
    if upper_wick > body0 * 2 and lower_wick < body0 * 0.5 and cl0 < o0:
        return "Shooting Star"
    if body0 < rng0 * 0.15:
        return "Doji"
    if cl0 > o0 and cl1 > float(c1["Open"]) and cl0 > cl1:
        return "Momentum UP"
    if cl0 < o0 and cl1 < float(c1["Open"]) and cl0 < cl1:
        return "Momentum DOWN"
    return "No Clear Pattern"

with st.spinner("Live Data Load Ho Raha Hai... 30 Sec Wait Karo"):
    data_list = []
    for item in stocks_list:
        name = item[0]
        symbol = item[1]
        df = yf.download(symbol, period="5d", interval="5m", progress=False, auto_adjust=False)
        if df.empty:
            continue
        if len(df) < 10:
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
        if today_df.empty:
            continue
        if prev_df.empty:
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
        row = []
        row.append(name)
        row.append(round(curr, 2))
        row.append(round(change, 2))
        row.append(round(gap, 2))
        row.append(orb_status)
        row.append(pdh_status)
        row.append(vol_txt)
        row.append(round(vol_ratio, 2))
        row.append(first_txt)
        row.append(round(rsi, 1))
        row.append(vol)
        row.append(round(prev_high, 2))
        row.append(round(prev_low, 2))
        row.append(round(orb_high, 2))
        row.append(round(orb_low, 2))
        data_list.append(row)

cols = ["Symbol", "Price", "Change %", "Gap %", "ORB", "PDH", "Vol Spike", "VolRatio", "1st Candle", "RSI", "Volume", "PrevHigh", "PrevLow", "ORB_H", "ORB_L"]
df_final = pd.DataFrame(data_list, columns=cols)
if not df_final.empty:
    signals = []
    reasons = []
    for _, row in df_final.iterrows():
        ch = row["Change %"]
        gap = row["Gap %"]
        orb = row["ORB"]
        pdh = row["PDH"]
        vr = row["VolRatio"]
        rsi = row["RSI"]
        if "PDH BREAK" in pdh and "ORB UP" in orb and vr >= 1.5 and 50 < rsi < 70:
            signals.append("STRONG BUY")
            reasons.append("PDH + ORB + Vol")
        elif "ORB UP" in orb and vr >= 1.5 and rsi > 50:
            signals.append("BUY")
            reasons.append("ORB UP + Vol")
        elif "PDH BREAK" in pdh and vr >= 1.2:
            signals.append("BUY")
            reasons.append("Kal High Tuta")
        elif "PDL BREAK" in pdh and "ORB DOWN" in orb:
            signals.append("STRONG SELL")
            reasons.append("PDL + ORB DOWN")
        elif "ORB DOWN" in orb and vr >= 1.2:
            signals.append("SELL")
            reasons.append("ORB Low Tuta")
        elif gap >= 1.5 and ch >= 1.0 and vr >= 1.5:
            signals.append("BUY")
            reasons.append("Gap Up + Vol")
        elif gap <= -1.5 and ch < -0.5:
            signals.append("SELL")
            reasons.append("Gap Down Weak")
        elif rsi >= 72:
            signals.append("WAIT")
            reasons.append("Overbought")
        elif rsi <= 28:
            signals.append("WAIT")
            reasons.append("Oversold")
        elif ch >= 0.8 and vr >= 1.2:
            signals.append("WATCH")
            reasons.append("Vol aa raha hai")
        elif ch >= 0.5:
            signals.append("WATCH")
            reasons.append("Halka up")
        elif ch >= -0.5:
            signals.append("NEUTRAL")
            reasons.append("ORB ke andar")
        else:
            signals.append("AVOID")
            reasons.append("Weak hai")
    df_final["Signal"] = signals
    df_final["Reason"] = reasons
    df_final = df_final.sort_values("Change %", ascending=False)

st.markdown("### 📊 Market Overview")
if not df_final.empty:
    buy = len(df_final[df_final["Signal"].str.contains("BUY")])
    sell = len(df_final[df_final["Signal"].str.contains("SELL")])
    watch = len(df_final[df_final["Signal"].str.contains("WATCH")])
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("🟢 BUY Signals", buy)
    c2.metric("🔴 SELL Signals", sell)
    c3.metric("👀 WATCH", watch)
    c4.metric("Total Stocks", len(df_final))
    t1, t2 = st.columns(2)
    with t1:
        tg = df_final.iloc[0]
        st.success("TOP GAINER: " + str(tg["Symbol"]) + "  " + str(tg["Change %"]) + "%")
    with t2:
        tl = df_final.iloc[-1]
        st.error("TOP LOSER: " + str(tl["Symbol"]) + "  " + str(tl["Change %"]) + "%")

st.markdown("### 📋 Live Scanner - All Stocks")
if not df_final.empty:
    cols_show = ["Symbol", "Price", "Change %", "Gap %", "ORB", "PDH", "Vol Spike", "RSI", "1st Candle", "Signal", "Reason"]
    show = df_final[cols_show]
    st.dataframe(show, use_container_width=True, hide_index=True, height=520)
else:
    st.warning("Market band hai. Monday 9:15 ko live dikhega.")

st.divider()
st.markdown("### 🎯 Stock Detail - Professional Analysis")
all_names = []
for x in stocks_list:
    all_names.append(x[0])
default_stock = df_final.iloc[0]["Symbol"] if not df_final.empty else "RELIANCE"
sel_idx = all_names.index(default_stock)
sel = st.selectbox("Stock Select Karo", all_names, index=sel_idx)
sel_symbol = ""
for x in stocks_list:
    if x[0] == sel:
        sel_symbol = x[1]

d = yf.download(sel_symbol, period="5d", interval="5m", progress=False, auto_adjust=False)
if isinstance(d.columns, pd.MultiIndex):
    d.columns = d.columns.get_level_values(0)
d = d.reset_index()
d["Date"] = pd.to_datetime(d["Datetime"]).dt.date
today = d["Date"].iloc[-1]
mask_today2 = d["Date"] == today
today_df = d
