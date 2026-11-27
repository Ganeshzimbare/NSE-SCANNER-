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
        today_df = df[df["Date"] == today].copy()
        prev_df = df[df["Date"] < today]
        if today_df.empty or prev_df.empty:
            continue
        # KAL KA DATA - FIXED
        prev_last = prev_df["Date"].iloc[-1]
        prev_day = prev_df[prev_df["Date"] == prev_last]
        prev_close = float(prev_df["Close"].iloc[-1])
        prev_high = float(prev_day["High"].max())
        prev_low = float(prev_day["Low"].min())
        prev_vol = int(prev_day["Volume"].sum())
        open_p = float(today_df["Open"].iloc[0])
        curr = float(today_df["Close"].iloc[-1])
        vol = int(today_df["Volume"].sum())
        change = ((curr - open_p) / open_p) * 100
        gap = ((open_p - prev_close) / prev_close) * 100
        # ORB
        orb_df = today_df.head(3)
        orb_high = float(orb_df["High"].max())
        orb_low = float(orb_df["Low"].min())
        orb_status = "Inside"
        if curr > orb_high:
            orb_status = "ORB UP"
        elif curr < orb_low:
            orb_status = "ORB DOWN"
        # PDH
        pdh_status = ""
        if curr > prev_high:
            pdh_status = "PDH BREAK"
        elif curr < prev_low:
            pdh_status = "PDL BREAK"
        # VOL SPIKE
        vol_ratio = vol / (prev_vol + 1)
        if vol_ratio >= 2.5:
            vol_txt = str(round(vol_ratio, 1)) + "x HOT"
        elif vol_ratio >= 1.5:
            vol_txt = str(round(vol_ratio, 1)) + "x GOOD"
        elif vol_ratio >= 1.0:
            vol_txt = str(round(vol_ratio, 1)) + "x"
        else:
            vol_txt = str(round(vol_ratio, 1)) + "x LOW"
        # PEHLI CANDLE
        first = today_df.iloc[0]
        if float(first["Close"]) > float(first["Open"]):
            first_txt = "Green"
        elif float(first["Close"]) < float(first["Open"]):
            first_txt = "Red"
        else:
            first_txt = "Doji"
        # RSI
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
            "ORB_H": round(orb_high, 2),
            "ORB_L": round(orb_low, 2)
        })
    except:
        continue

df_final = pd.DataFrame(data_list)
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
        first = row["1st Candle"]
        if "PDH BREAK" in pdh and "ORB UP" in orb and vr >= 1.5 and 50 < rsi < 70:
            signals.append("STRONG BUY")
            reasons.append("JACKPOT PDH+ORB+Vol")
        elif "ORB UP" in orb and vr >= 1.5 and rsi > 50:
            signals.append("BUY")
            reasons.append("ORB UP + Vol + RSI")
        elif "PDH BREAK" in pdh and vr >= 1.2:
            signals.append("BUY")
            reasons.append("Kal High Tuta + Vol")
        elif "PDL BREAK" in pdh and "ORB DOWN" in orb:
            signals.append("STRONG SELL")
            reasons.append("PDL+ORB DOWN")
        elif "ORB DOWN" in orb and vr >= 1.2:
            signals.append("SELL")
            reasons.append("ORB Low Tuta + Vol")
        elif gap >= 1.5 and ch >= 1.0 and vr >= 1.5:
            signals.append("BUY")
            reasons.append("Gap Up + Vol Spike")
        elif gap <= -1.5 and ch < -0.5:
            signals.append("SELL")
            reasons.append("Gap Down Weak")
        elif rsi >= 72:
            signals.append("WAIT OVERBOUGHT")
            reasons.append("RSI high hai")
        elif rsi <= 28:
            signals.append("WAIT OVERSOLD")
            reasons.append("RSI low hai")
        elif ch >= 0.8 and vr >= 1.2:
            signals.append("WATCH")
            reasons.append("Vol aa raha hai")
        elif ch >= 0.5:
            signals.append("WATCH")
            reasons.append("Halka up")
        elif ch >= -0.5:
            signals.append("NEUTRAL")
            reasons.append("ORB ke andar wait karo")
        else:
            signals.append("AVOID")
            reasons.append("Weak hai")
    df_final["Signal"] = signals
    df_final["Reason"] = reasons
    df_final = df_final.sort_values("Change %", ascending=False)

if not df_final.empty:
    buy = len(df_final[df_final["Signal"].str.contains("BUY")])
    sell = len(df_final[df_final["Signal"].str.contains("SELL")])
    watch = len(df_final[df_final["Signal"].str.contains("WATCH")])
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("BUY", buy)
    c2.metric("SELL", sell)
    c3.metric("WATCH", watch)
    c4.metric("Total", len(df_final))
    t1, t2 = st.columns(2)
    with t1:
        tg = df_final.iloc[0]
        st.success(f"TOP GAINER: {tg['Symbol']} - {tg['Change %']}%")
    with t2:
        tl = df_final.iloc[-1]
        st.error(f"TOP LOSER: {tl['Symbol']} - {tl['Change %']}%")

st.markdown("### All Stocks - PRO MAX Signal")
if not df_final.empty:
    show = df_final[["Symbol", "Price", "Change %", "Gap %", "ORB", "PDH", "Vol Spike", "RSI", "1st Candle", "Signal", "Reason"]]
    st.dataframe(show, use_container_width=True, hide_index=True, height=550)
else:
    st.warning("Market band hai. Monday 9:15 ko live dikhega.")

st.divider()
st.markdown("### Stock Chuno - Full Analysis")
default_stock = df_final.iloc[0]["Symbol"] if not df_final.empty else "RELIANCE"
sel = st.selectbox("Stock", list(stocks.keys()), index=list(stocks.keys()).index(default_stock), label_visibility="collapsed")
if sel:
    try:
        d = yf.download(stocks[sel], period="5d", interval="5m", progress=False, auto_adjust=False)
        if isinstance(d.columns, pd.MultiIndex):
            d.columns = d.columns.get_level_values(0)
        d = d.reset_index()
        d["Date"] = pd.to_datetime(d["Datetime"]).dt.date
        today = d["Date"].iloc[-1]
        today_df = d[d["Date"] == today].copy()
        prev_df = d[d["Date"] < today]
        prev_last2 = prev_df["Date"].iloc[-1]
        prev_day2 = prev_df[prev_df["Date"] == prev_last2]
        prev_high = float(prev_day2["High"].max())
        prev_low = float(prev_day2["Low"].min())
        prev_close = float(prev_df["Close"].iloc[-1])
        prev_vol = int(prev_day2["Volume"].sum())
        curr_vol = int(today_df["Volume"].sum())
        vol_ratio = curr_vol / (prev_vol + 1)
        today_df["VWAP"] = (today_df["Close"] * today_df["Volume"]).cumsum() / today_df["Volume"].cumsum()
        today_df["RSI"] = calc_rsi(today_df["Close"])
        today_df["EMA20"] = today_df["Close"].ewm(span=20).mean()
        curr = float(today_df["Close"].iloc[-1])
        vwap = float(today_df["VWAP"].iloc[-1])
        rsi = float(today_df["RSI"].iloc[-1])
        if pd.isna(rsi):
            rsi = 50
        open_p = float(today_df["Open"].iloc[0])
        ch = ((curr - open_p) / open_p) * 100
        gap = ((open_p - prev_close) / prev_close) * 100
        orb_h = float(today_df.head(3)["High"].max())
        orb_l = float(today_df.head(3)["Low"].min())
        first = today_df.iloc[0]
        if float(first["Close"]) > float(first["Open"]):
            first_txt = "Green"
        else:
            first_txt = "Red"
        st.markdown(f"#### {sel} - {round(curr,2)} Rs ({round(ch,2)}%) | Gap: {round(gap,2)}% | 1st: {first_txt}")
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("VWAP", round(vwap, 2))
        m2.metric("RSI", round(rsi, 1))
        m3.metric("Vol Spike", str(round(vol_ratio, 1)) + "x")
        m4.metric("ORB / Kal High", str(round(orb_h, 2)) + " / " + str(round(prev_high, 2)))
        st.markdown("**Buying / Selling Kab Karni Hai?**")
        if curr > orb_h and curr > vwap and curr > prev_high and 50 < rsi < 70:
            st.success(f"JACKPOT BUY - Entry {round(curr,2)} Target {round(curr*1.015,2)} SL {round(orb_h,2)}")
        elif curr > orb_h and curr > vwap:
            st.success(f"BUY ZONE - ORB High {round(orb_h,2)} tuta. Entry {round(curr,2)} SL {round(orb_h,2)}")
        elif curr < orb_l and curr < vwap:
            st.error(f"SELL ZONE - ORB Low {round(orb_l,2)} tuta. SL {round(orb_l,2)}")
        elif rsi >= 70:
            st.warning(f"OVERBOUGHT - RSI {round(rsi,1)} hai. VWAP {round(vwap,2)} pe aane do.")
        elif curr < vwap:
            st.error(f"WEAK - VWAP {round(vwap,2)} ke neeche hai.")
        else:
            st.info(f"ORB KE ANDAR - Upar {round(orb_h,2)} tute toh BUY, neeche {round(orb_l,2)} tute toh SELL.")
        fig = go.Figure(data=[go.Candlestick(x=today_df["Datetime"], open=today_df["Open"], high=today_df["High"], low=today_df["Low"], close=today_df["Close"], name="Candle")])
        fig.add_trace(go.Scatter(x=today_df["Datetime"], y=today_df["VWAP"], line=dict(color="orange", width=2), name="VWAP"))
        fig.add_trace(go.Scatter(x=today_df["Datetime"], y=today_df["EMA20"], line=dict(color="blue", width=1), name="EMA 20"))
        fig.add_hline(y=orb_h, line_dash="dash", line_color="green", annotation_text="ORB High")
        fig.add_hline(y=orb_l, line_dash="dash", line_color="red", annotation_text="ORB Low")
        fig.add_hline(y=prev_high, line_dash="dot", line_color="purple", annotation_text="Kal High")
        fig.add_hline(y=prev_low, line_dash="dot", line_color="purple", annotation_text="Kal Low")
        fig.update_layout(title=f"{sel} - 5 Min Candle", xaxis_rangeslider_visible=False, height=460)
        st.plotly_chart(fig, use_container_width=True)
    except:
        st.write("Chart load nahi hua")
st.caption("Educational Only. SL jarur lagao.")
