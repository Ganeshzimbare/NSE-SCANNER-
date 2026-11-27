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
    .block-container { padding-top: 1rem; padding-bottom: 1rem; padding-left: 0.8rem; padding-right: 0.8rem; }
    h1 { font-size: 26px !important; margin-bottom: 2px !important; }
    [data-testid="stMetric"] { background: #1a1a1a; border-radius: 12px; padding: 10px; border: 1px solid #333; }
    [data-testid="stMetricLabel"] { font-size: 12px !important; color: #aaa !important; }
    [data-testid="stMetricValue"] { font-size: 22px !important; }
</style>
""", unsafe_allow_html=True)

st.title("⚡ NSE Intraday Scanner - PRO MAX")
st.caption(f"🟢 LIVE  •  Last Update: {datetime.datetime.now().strftime('%H:%M:%S')}  •  ORB + Gap + PDH + Volume Spike + RSI + 1st Candle")

stocks = {
    "RELIANCE": "RELIANCE.NS", "HDFCBANK": "HDFCBANK.NS", "ICICIBANK": "ICICIBANK.NS",
    "INFY": "INFY.NS", "TCS": "TCS.NS", "BHARTIARTL": "BHARTIARTL.NS", "LT": "LT.NS",
    "ITC": "ITC.NS", "SBIN": "SBIN.NS", "KOTAKBANK": "KOTAKBANK.NS", "AXISBANK": "AXISBANK.NS",
    "BAJFINANCE": "BAJFINANCE.NS", "MARUTI": "MARUTI.NS", "M&M": "M&M.NS",
    "SUNPHARMA": "SUNPHARMA.NS", "TITAN": "TITAN.NS", "TATAMOTORS": "TATAMOTORS.NS",
    "TATASTEEL": "TATASTEEL.NS", "ONGC": "ONGC.NS", "ADANIENT": "ADANIENT.NS",
    "NTPC": "NTPC.NS", "POWERGRID": "POWERGRID.NS", "HINDALCO": "HINDALCO.NS",
    "JSWSTEEL": "JSWSTEEL.NS", "TATACONSUM": "TATACONSUM.NS", "HCLTECH": "HCLTECH.NS",
    "TECHM": "TECHM.NS", "WIPRO": "WIPRO.NS", "BEL": "BEL.NS", "TRENT": "TRENT.NS",
    "ASIANPAINT": "ASIANPAINT.NS", "ULTRACEMCO": "ULTRACEMCO.NS", "COALINDIA": "COALINDIA.NS",
    "BPCL": "BPCL.NS", "CIPLA": "CIPLA.NS", "GRASIM": "GRASIM.NS", "ADANIPORTS": "ADANIPORTS.NS",
    "SUZLON": "SUZLON.NS", "YESBANK": "YESBANK.NS", "IRFC": "IRFC.NS", "RVNL": "RVNL.NS",
    "IREDA": "IREDA.NS", "IDEA": "IDEA.NS", "VEDL": "VEDL.NS", "JIOFIN": "JIOFIN.NS",
    "ZOMATO": "ETERNAL.NS", "PAYTM": "PAYTM.NS"
}

def calc_rsi(series, period=14):
    delta = series.diff()
    gain = delta.where(delta>0,0).rolling(period).mean()
    loss = -delta.where(delta<0,0).rolling(period).mean()
    rs = gain/(loss+1e-9)
    return 100 - (100/(1+rs))

# --- DATA ---
data_list = []
for name, symbol in stocks.items():
    try:
        df = yf.download(symbol, period="5d", interval="5m", progress=False, auto_adjust=False)
        if df.empty or len(df) < 10: continue
        if isinstance(df.columns, pd.MultiIndex): df.columns = df.columns.get_level_values(0)
        df = df.reset_index()
        df["Date"] = pd.to_datetime(df["Datetime"]).dt.date
        today = df["Date"].iloc[-1]
        today_df = df[df["Date"]==today].copy()
        prev_df = df[df["Date"]<today]
        if today_df.empty or prev_df.empty: continue

        prev_close = float(prev_df["Close"].iloc[-1])
        prev_high = float(prev_df.groupby("Date")["High"].max().iloc[-1])
        prev_low = float(prev_df.groupby("Date")["Low"].min().iloc[-1])
        prev_vol = int(prev_df.groupby("Date")["Volume"].sum().iloc[-1]) if len(prev_df.groupby("Date"))>0 else 1

        open_p = float(today_df["Open"].iloc[0]); curr = float(today_df["Close"].iloc[-1])
        high = float(today_df["High"].max()); low = float(today_df["Low"].min()); vol = int(today_df["Volume"].sum())
        change = ((curr - open_p) / open_p) * 100
        gap = ((open_p - prev_close) / prev_close) * 100

        # 1. ORB
        orb_df = today_df.head(3)
        orb_high = float(orb_df["High"].max()); orb_low = float(orb_df["Low"].min())
        orb_status = "Inside"
        if curr > orb_high: orb_status = "🔥 ORB UP"
        elif curr < orb_low: orb_status = "🔻 ORB DOWN"

        # 2. PDH / PDL
        pdh_status = ""
        if curr > prev_high: pdh_status = "🚀 PDH BREAK"
        elif curr < prev_low: pdh_status = "📉 PDL BREAK"

        # 3. VOLUME SPIKE - Aaj vs Kal
        vol_ratio = vol / (prev_vol + 1) if prev_vol>0 else 1
        if vol_ratio >= 2.5: vol_txt = f"🔥 {round(vol_ratio,1)}x"
        elif vol_ratio >= 1.5: vol_txt = f"✅ {round(vol_ratio,1)}x"
        elif vol_ratio >= 1.0: vol_txt = f"{round(vol_ratio,1)}x"
        else: vol_txt = f"💤 {round(vol_ratio,1)}x"

        # 4. PEHLI CANDLE 9:15
        first = today_df.iloc[0]
        if float(first["Close"]) > float(first["Open"]): first_txt = "🟢 Green"
        elif float(first["Close"]) < float(first["Open"]): first_txt = "🔴 Red"
        else: first_txt = "⚪ Doji"

        # 5. RSI
        rsi_series = calc_rsi(today_df["Close"])
        rsi = float(rsi_series.iloc[-1]) if not pd.isna(rsi_series.iloc[-1]) else 50

        data_list.append({
            "Symbol": name, "Price": round(curr,2), "Change %": round(change,2),
            "Gap %": round(gap,2), "ORB": orb_status, "PDH": pdh_status,
            "Vol Spike": vol_txt, "VolRatio": round(vol_ratio,2), "1st Candle": first_txt,
            "RSI": round(rsi,1), "Volume": vol, "PrevHigh": round(prev_high,2), "PrevLow": round(prev_low,2),
            "ORB_H": round(orb_high,2), "ORB_L": round(orb_low,2), "High": round(high,2), "Low": round(low,2)
        })
    except: continue

df_final = pd.DataFrame(data_list)
if not df_final.empty:
    signals=[]; reasons=[]
    for _, row in df_final.iterrows():
        ch=row["Change %"]; gap=row["Gap %"]; orb=row["ORB"]; pdh=row["PDH"]; vr=row["VolRatio"]; rsi=row["RSI"]; first=row["1st Candle"]
        # PRO MAX LOGIC - SAB COMBINE
        if "PDH BREAK" in pdh and "ORB UP" in orb and vr>=1.5 and 50<rsi<70:
            signals.append("🟢 STRONG BUY"); reasons.append(f"JACKPOT: PDH+ORB+Vol {vr}x+RSI {rsi} | 1st {first}")
        elif "ORB UP" in orb and vr>=1.5 and rsi>50:
            signals.append("🟢 BUY"); reasons.append(f"ORB UP + Vol {vr}x + RSI {rsi} | 1st {first}")
        elif "PDH BREAK" in pdh and vr>=1.2:
            signals.append("🟢 BUY"); reasons.append(f"Kal High Tuta + Vol {vr}x")
        elif "PDL BREAK" in pdh and "ORB DOWN" in orb:
            signals.append("🔴 STRONG SELL"); reasons.append(f"PDL+ORB DOWN - Tez girega | 1st {first}")
        elif "ORB DOWN" in orb and vr>=1.2:
            signals.append("🔴 SELL"); reasons.append(f"ORB Low Tuta + Vol {vr}x - Short Zone")
        elif gap >= 1.5 and ch >= 1.0 and vr>=1.5:
            signals.append("🟢 BUY"); reasons.append(f"Gap Up {gap}% + Vol Spike {vr}x")
        elif gap <= -1.5 and ch < -0.5:
            signals.append("🔴 SELL"); reasons.append(f"Gap Down {gap}% - Weak")
        elif rsi >= 72:
            signals.append("🟡 WAIT - OVERBOUGHT"); reasons.append(f"RSI {rsi} bahut high hai, upar mat lo")
        elif rsi <= 28:
            signals.append("🟡 WAIT - OVERSOLD"); reasons.append(f"RSI {rsi} bahut low hai, girke ruk sakta hai")
        elif ch>=0.8 and vr>=1.2:
            signals.append("🟡 WATCH"); reasons.append(f"Volume aa raha hai {vr}x, ORB ka wait")
        elif ch>=0.5:
            signals.append("🟡 WATCH"); reasons.append(f"Halka up, Vol {vr}x")
        elif ch>=-0.5:
            signals.append("⚪ NEUTRAL"); reasons.append("ORB ke andar, wait karo")
        else:
            signals.append("🔴 AVOID"); reasons.append(f"{ch}% down, Weak")
    df_final["Signal"]=signals; df_final["Reason"]=reasons
    df_final=df_final.sort_values("Change %", ascending=False)

# --- TOP CARDS ---
if not df_final.empty:
    buy = len(df_final[df_final["Signal"].str.contains("BUY")]); sell = len(df_final[df_final["Signal"].str.contains("SELL")]); watch = len(df_final[df_final["Signal"].str.contains("WATCH")])
    c1,c2,c3,c4 = st.columns(4); c1.metric("🟢 BUY", buy); c2.metric("🔴 SELL", sell); c3.metric("🟡 WATCH", watch); c4.metric("Total", len(df_final))

# --- TOP GAINER / LOSER ---
if not df_final.empty:
    t1, t2 = st.columns(2)
    with t1:
        top_g = df_final.iloc[0]
        st.success(f"🏆 **TOP GAINER: {top_g['Symbol']}** - {top_g['Change %']}% | Gap {top_g['Gap %']}% | Vol {top_g['Vol Spike']} | {top_g['Signal']}")
    with t2:
        top_l = df_final.iloc[-1]
        st.error(f"📉 **TOP LOSER: {top_l['Symbol']}** - {top_l['Change %']}% | Gap {top_l['Gap %']}% | Vol {top_l['Vol Spike']} | {top_l['Signal']}")

st.markdown("### 🔥 All Stocks - PRO MAX Signal")
if not df_final.empty:
    show = df_final[["Symbol","Price","Change %","Gap %","ORB","PDH","Vol Spike","RSI","1st Candle","Signal","Reason"]].copy()
    st.dataframe(show, use_container_width=True, hide_index=True,
        column_config={
            "Symbol": st.column_config.TextColumn("Stock", width="medium"),
            "Price": st.column_config.NumberColumn("Price ₹", format="%.2f"),
            "Change %": st.column_config.NumberColumn("Change %", format="%.2f%%"),
            "Gap %": st.column_config.NumberColumn("Gap %", format="%.2f%%"),
            "ORB": st.column_config.TextColumn("ORB 9:30", width="medium"),
            "PDH": st.column_config.TextColumn("Kal Level", width="medium"),
            "Vol Spike": st.column_config.TextColumn("Volume", width="small"),
            "RSI": st.column_config.NumberColumn("RSI", format="%.0f"),
            "1st Candle": st.column_config.TextColumn("9:15 Candle", width="medium"),
            "Signal": st.column_config.TextColumn("Signal", width="medium"),
            "Reason": st.column_config.TextColumn("Kyu?", width="large"),
        }, height=550)
else:
    st.warning("Market band hai. Monday 9:15 ko live dikhega.")

st.divider()
st.markdown("### 👆 Stock Chuno - Full Analysis")
default_stock = df_final.iloc[0]["Symbol"] if not df_final.empty else "RELIANCE"
sel = st.selectbox("Stock", list(stocks.keys()), index=list(stocks.keys()).index(default_stock), label_visibility="collapsed")

if sel:
    try:
        d = yf.download(stocks[sel], period="5d", interval="5m", progress=False, auto_adjust=False)
        if isinstance(d.columns, pd.MultiIndex): d.columns = d.columns.get_level_values(0)
        d = d.reset_index(); d["Date"] = pd.to_datetime(d["Datetime"]).dt.date
        today = d["Date"].iloc[-1]; today_df = d[d["Date"]==today].copy(); prev_df = d[d["Date"]<today]
        prev_high = float(prev_df.groupby("Date")["High"].max().iloc[-1]); prev_low = float(prev_df.groupby("Date")["Low"].min().iloc[-1]); prev_close = float(prev_df["Close"].iloc[-1])
        prev_vol = int(prev_df.groupby("
