import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from streamlit_autorefresh import st_autorefresh
import datetime

st.set_page_config(page_title="NSE Intraday Scanner", layout="wide")
st_autorefresh(interval=60 * 1000, key="refresh")

st.title("⚡ NSE Intraday Scanner - BUY / SELL + Reason")
st.caption(f"Last Update: {datetime.datetime.now().strftime('%H:%M:%S')} | Auto-Refresh: Har 60 Sec")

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

# --- SCANNER ---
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
        data_list.append({"Symbol": name, "Price": round(curr,2), "Open": round(open_p,2), "High": round(high,2), "Low": round(low,2), "Change %": round(change,2), "Volume": vol, "Dist_High_%": round(dist_high,2)})
    except: continue

df_final = pd.DataFrame(data_list)
if not df_final.empty:
    avg_vol = df_final["Volume"].median()
    signals=[]; reasons=[]
    for _, row in df_final.iterrows():
        ch=row["Change %"]; vol=row["Volume"]; dist=row["Dist_High_%"]; high_vol=vol>avg_vol*1.2
        if ch>=1.5 and high_vol and dist<0.5: signals.append("🟢 STRONG BUY"); reasons.append(f"Top Gainer +{ch}% | High Volume | Day High ke paas")
        elif ch>=1.5 and high_vol: signals.append("🟢 BUY"); reasons.append(f"+{ch}% up | Volume strong | Momentum me")
        elif ch>=0.8 and high_vol: signals.append("🟡 WATCH"); reasons.append(f"+{ch}% up | Volume aa raha hai | Confirm hone do")
        elif ch>=0.5: signals.append("🟡 WATCH"); reasons.append(f"+{ch}% up | Volume kam | Wait karo")
        elif ch>=-0.5: signals.append("⚪ NEUTRAL"); reasons.append(f"Sideways {ch}% | No clear move")
        elif ch<-1.5: signals.append("🔴 AVOID / SELL"); reasons.append(f"{ch}% down | Gir raha hai | Mat pakdo")
        else: signals.append("🔴 AVOID"); reasons.append(f"{ch}% down | Weak hai")
    df_final["Signal"]=signals; df_final["Reason"]=reasons
    df_final=df_final.sort_values("Change %", ascending=False).drop(columns=["Dist_High_%"])

c1,c2,c3,c4 = st.columns(4)
if not df_final.empty:
    c1.metric("Total", len(df_final)); c2.metric("🟢 BUY", len(df_final[df_final["Signal"].str.contains("BUY")]))
    c3.metric("🟡 WATCH", len(df_final[df_final["Signal"].str.contains("WATCH")])); c4.metric("🔴 AVOID", len(df_final[df_final["Signal"].str.contains("AVOID")]))

st.subheader("🔥 Top 10 - Signal ke saath")
if not df_final.empty:
    st.dataframe(df_final.head(15), use_container_width=True)

# --- YAHI TERA CLICK WALA PART HAI ---
st.divider()
st.subheader("👆 Stock pe Touch karo - Full Analysis Khulega")
st.caption("Upar table me jo stock pasand aaya, usko yaha se chuno. Neeche uska Candlestick + Pattern + Buying Time sab khul jayega.")

# Default me Top Gainer hi select rahega
default_stock = df_final.iloc[0]["Symbol"] if not df_final.empty else "RELIANCE"
sel = st.selectbox("Stock chuno (Table wala hi stock chuno)", list(stocks.keys()), index=list(stocks.keys()).index(default_stock))

# --- DETAILED ANALYSIS ---
if sel:
    st.subheader(f"📊 {sel} - Detailed Analysis")
    try:
        d = yf.download(stocks[sel], period="1d", interval="5m", progress=False, auto_adjust=False)
        if isinstance(d.columns, pd.MultiIndex): d.columns = d.columns.get_level_values(0)
        d = d.reset_index()
        d["VWAP"] = (d["Close"]*d["Volume"]).cumsum() / d["Volume"].cumsum()
        # RSI 14
        delta = d["Close"].diff()
        gain = delta.where(delta>0,0).rolling(14).mean(); loss = -delta.where(delta<0,0).rolling(14).mean()
        rs = gain/(loss+1e-9); d["RSI"] = 100 - (100/(1+rs))
        # EMA
        d["EMA20"] = d["Close"].ewm(span=20).mean()

        curr = float(d["Close"].iloc[-1]); vwap = float(d["VWAP"].iloc[-1]); rsi = float(d["RSI"].iloc[-1]) if not pd.isna(d["RSI"].iloc[-1]) else 50
        day_high = float(d["High"].max()); day_low = float(d["Low"].min())
        open_p = float(d["Open"].iloc[0]); ch = ((curr-open_p)/open_p)*100

        m1,m2,m3,m4 = st.columns(4)
        m1.metric("Price", round(curr,2), f"{round(ch,2)}%")
        m2.metric("VWAP", round(vwap,2), "Upar" if curr>vwap else "Neeche")
        m3.metric("RSI (14)", round(rsi,1))
        m4.metric("Day High / Low", f"{round(day_high,2)} / {round(day_low,2)}")

        # --- BUYING DECISION BOX ---
        st.markdown("### 🎯 Buying Kab Karni Hai?")
        if curr > vwap and rsi > 50 and rsi < 70 and ch > 0.8:
            st.success(f"✅ **ABHI BUYING ZONE ME HAI** - Reason: Price VWAP ({round(vwap,2)}) ke UPAR hai + RSI {round(rsi,1)} healthy hai + Momentum up hai. Agar Day High {round(day_high,2)} tuta toh aur upar jayega.")
            st.write(f"**Entry:** {round(curr,2)} ke paas | **Target:** {round(day_high,2)} (Day High) | **Stop Loss:** {round(vwap,2)} (VWAP ke neeche nikal jao)")
        elif curr > vwap and rsi >= 70:
            st.warning(f"⚠️ **OVERBOUGHT HAI, ABHI MAT LO** - Reason: RSI {round(rsi,1)} bahut zyada hai (70+). Price bahut upar aa gaya hai. Thoda neeche aake VWAP {round(vwap,2)} pe aaye tab lena.")
        elif curr < vwap:
            st.error(f"🔴 **ABHI MAT LO - WEAK HAI** - Reason: Price VWAP ({round(vwap,2)}) ke NEECHE hai. Matlab sellers strong hai. Jab tak VWAP ke upar na aaye, wait karo.")
        else:
            st.info(f"🟡 **WAIT KARO** - Reason: Price VWAP ke paas hai, clear signal nahi hai. 2-3 candle aur dekh lo.")

        # --- CANDLESTICK CHART ---
        fig = go.Figure(data=[go.Candlestick(x=d["Datetime"], open=d["Open"], high=d["High"], low=d["Low"], close=d["Close"], name="Candle")])
        fig.add_trace(go.Scatter(x=d["Datetime"], y=d["VWAP"], line=dict(color="orange", width=2), name="VWAP"))
        fig.add_trace(go.Scatter(x=d["Datetime"], y=d["EMA20"], line=dict(color="blue", width=1), name="EMA 20"))
        fig.update_layout(title=f"{sel} - 5 Min Candlestick + VWAP (Orange) + EMA (Blue)", xaxis_rangeslider_visible=False, height=500)
        st.plotly_chart(fig, use_container_width=True)

        st.markdown("**Chart kaise padhe:**")
        st.write(f"- **Green Candle** = Buyer strong | **Red Candle** = Seller strong")
        st.write(f"- **Orange Line (VWAP)** = Din ka average price. Iske upar rahe toh BUY, neeche rahe toh AVOID")
        st.write(f"- **Support:** {round(day_low,2)} (Yaha se neeche gaya toh aur girega) | **Resistance:** {round(day_high,2)} (Yaha se upar gaya toh tezi aayegi)")

        # Full table bhi
        st.subheader("📋 Saare 50 Stocks")
        st.dataframe(df_final, use_container_width=True)

    except Exception as e:
        st.write("Chart load nahi hua, thodi der baad try karo")

st.caption("Educational Only. Signal logic hai, guarantee nahi. Apna SL jarur lagao.")
