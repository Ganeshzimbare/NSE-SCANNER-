import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from streamlit_autorefresh import st_autorefresh
import datetime

st.set_page_config(page_title="NSE Scanner", layout="wide", initial_sidebar_state="collapsed")
st_autorefresh(interval=60 * 1000, key="refresh")

# --- CLEAN UI CSS ---
st.markdown("""
<style>
    .block-container { padding-top: 1rem; padding-bottom: 1rem; padding-left: 0.8rem; padding-right: 0.8rem; }
    h1 { font-size: 26px !important; margin-bottom: 2px !important; }
    [data-testid="stMetric"] { background: #1a1a1a; border-radius: 12px; padding: 10px; border: 1px solid #333; }
    [data-testid="stMetricLabel"] { font-size: 12px !important; color: #aaa !important; }
    [data-testid="stMetricValue"] { font-size: 22px !important; }
    div[data-testid="stDataFrame"] { border-radius: 12px; overflow: hidden; }
</style>
""", unsafe_allow_html=True)

st.title("⚡ NSE Intraday Scanner")
st.caption(f"🟢 LIVE  •  Last Update: {datetime.datetime.now().strftime('%H:%M:%S')}  •  Auto-Refresh 60s")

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

# --- DATA ---
data_list = []
for name, symbol in stocks.items():
    try:
        df = yf.download(symbol, period="1d", interval="5m", progress=False, auto_adjust=False)
        if df.empty or len(df) < 2: continue
        if isinstance(df.columns, pd.MultiIndex): df.columns = df.columns.get_level_values(0)
        open_p = float(df["Open"].iloc[0]); curr = float(df["Close"].iloc[-1])
        high = float(df["High"].max()); low = float(df["Low"].min()); vol = int(df["Volume"].sum())
        change = ((curr - open_p) / open_p) * 100
        dist_high = ((high - curr) / high) * 100 if high>0 else 100
        data_list.append({"Symbol": name, "Price": round(curr,2), "Change %": round(change,2), "Volume": vol, "High": round(high,2), "Low": round(low,2), "Dist_High": round(dist_high,2)})
    except: continue

df_final = pd.DataFrame(data_list)
if not df_final.empty:
    avg_vol = df_final["Volume"].median()
    signals=[]; reasons=[]
    for _, row in df_final.iterrows():
        ch=row["Change %"]; vol=row["Volume"]; dist=row["Dist_High"]; high_vol=vol>avg_vol*1.2
        if ch>=1.5 and high_vol and dist<0.5: signals.append("🟢 STRONG BUY"); reasons.append("Top Gainer + High Volume + Day High ke paas")
        elif ch>=1.5 and high_vol: signals.append("🟢 BUY"); reasons.append("Momentum up + Volume strong")
        elif ch>=0.8 and high_vol: signals.append("🟡 WATCH"); reasons.append("Volume aa raha hai, confirm hone do")
        elif ch>=0.5: signals.append("🟡 WATCH"); reasons.append("Halka up hai, volume kam")
        elif ch>=-0.5: signals.append("⚪ NEUTRAL"); reasons.append("Sideways, koi move nahi")
        elif ch<-1.5: signals.append("🔴 AVOID"); reasons.append("Gir raha hai, mat pakdo")
        else: signals.append("🔴 AVOID"); reasons.append("Weak hai")
    df_final["Signal"]=signals; df_final["Reason"]=reasons
    df_final=df_final.sort_values("Change %", ascending=False)

# --- TOP CARDS - SAAF SUTHRE ---
if not df_final.empty:
    buy = len(df_final[df_final["Signal"].str.contains("BUY")])
    watch = len(df_final[df_final["Signal"].str.contains("WATCH")])
    avoid = len(df_final[df_final["Signal"].str.contains("AVOID")])
    c1,c2,c3 = st.columns(3)
    c1.metric("🟢 BUY", buy)
    c2.metric("🟡 WATCH", watch)
    c3.metric("🔴 AVOID", avoid)

# --- CLEAN TABLE - SIRF KAAM KI CHEEZ ---
st.markdown("### 🔥 Top Stocks")
if not df_final.empty:
    show = df_final[["Symbol","Price","Change %","Signal","Reason"]].copy()
    # Volume aur High/Low hata diye, isiliye ganda nahi lagega
    st.dataframe(
        show,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Symbol": st.column_config.TextColumn("Stock", width="medium"),
            "Price": st.column_config.NumberColumn("Price ₹", format="%.2f"),
            "Change %": st.column_config.NumberColumn("Change %", format="%.2f%%"),
            "Signal": st.column_config.TextColumn("Signal", width="medium"),
            "Reason": st.column_config.TextColumn("Kyu?", width="large"),
        },
        height=500
    )
else:
    st.warning("Market band hai. Monday 9:15 ko live dikhega.")

st.divider()

# --- DETAIL ANALYSIS ---
st.markdown("### 👆 Stock Chuno - Full Analysis")
st.caption("Upar wale table me jo pasand aaya, usko yaha chuno.")

default_stock = df_final.iloc[0]["Symbol"] if not df_final.empty else "RELIANCE"
sel = st.selectbox("Stock", list(stocks.keys()), index=list(stocks.keys()).index(default_stock), label_visibility="collapsed")

if sel:
    try:
        d = yf.download(stocks[sel], period="1d", interval="5m", progress=False, auto_adjust=False)
        if isinstance(d.columns, pd.MultiIndex): d.columns = d.columns.get_level_values(0)
        d = d.reset_index()
        d["VWAP"] = (d["Close"]*d["Volume"]).cumsum() / d["Volume"].cumsum()
        delta = d["Close"].diff()
        gain = delta.where(delta>0,0).rolling(14).mean(); loss = -delta.where(delta<0,0).rolling(14).mean()
        rs = gain/(loss+1e-9); d["RSI"] = 100 - (100/(1+rs))
        d["EMA20"] = d["Close"].ewm(span=20).mean()

        curr = float(d["Close"].iloc[-1]); vwap = float(d["VWAP"].iloc[-1]); rsi = float(d["RSI"].iloc[-1]) if not pd.isna(d["RSI"].iloc[-1]) else 50
        day_high = float(d["High"].max()); day_low = float(d["Low"].min())
        open_p = float(d["Open"].iloc[0]); ch = ((curr-open_p)/open_p)*100

        st.markdown(f"#### 📊 {sel} - {round(curr,2)} ₹  ({round(ch,2)}%)")
        m1,m2,m3 = st.columns(3)
        m1.metric("VWAP", round(vwap,2), "Upar ✅" if curr>vwap else "Neeche ❌")
        m2.metric("RSI", round(rsi,1))
        m3.metric("Day High / Low", f"{round(day_high,2)} / {round(day_low,2)}")

        st.markdown("**🎯 Buying Kab Karni Hai?**")
        if curr > vwap and 50 < rsi < 70 and ch > 0.8:
            st.success(f"✅ **BUYING ZONE ME HAI** - Price VWAP ke UPAR hai + RSI {round(rsi,1)} healthy hai. Entry: {round(curr,2)} | Target: {round(day_high,2)} | SL: {round(vwap,2)}")
        elif curr > vwap and rsi >= 70:
            st.warning(f"⚠️ **OVERBOUGHT - ABHI MAT LO** - RSI {round(rsi,1)} bahut zyada hai. VWAP {round(vwap,2)} pe aane do.")
        elif curr < vwap:
            st.error(f"🔴 **ABHI MAT LO - WEAK HAI** - Price VWAP {round(vwap,2)} ke NEECHE hai. Upar aane do.")
        else:
            st.info("🟡 **WAIT KARO** - Clear signal nahi hai. 2-3 candle aur dekho.")

        fig = go.Figure(data=[go.Candlestick(x=d["Datetime"], open=d["Open"], high=d["High"], low=d["Low"], close=d["Close"], name="Candle")])
        fig.add_trace(go.Scatter(x=d["Datetime"], y=d["VWAP"], line=dict(color="orange", width=2), name="VWAP"))
        fig.add_trace(go.Scatter(x=d["Datetime"], y=d["EMA20"], line=dict(color="blue", width=1), name="EMA 20"))
        fig.update_layout(title=f"{sel} - 5 Min Candle", xaxis_rangeslider_visible=False, height=420, margin=dict(l=10,r=10,t=40,b=10))
        st.plotly_chart(fig, use_container_width=True)

        st.caption(f"Support: {round(day_low,2)}  •  Resistance: {round(day_high,2)}  •  Orange = VWAP, Blue = EMA")
    except:
        st.write("Chart load nahi hua")

st.caption("Educational Only. Signal logic hai, guarantee nahi.")
