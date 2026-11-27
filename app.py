import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.express as px
from streamlit_autorefresh import st_autorefresh
import datetime

st.set_page_config(page_title="NSE Intraday Scanner", layout="wide")

# --- AUTO REFRESH HAR 60 SEC ---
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

data_list = []
for name, symbol in stocks.items():
    try:
        df = yf.download(symbol, period="1d", interval="5m", progress=False, auto_adjust=False)
        if df.empty or len(df) < 2: continue
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        open_p = float(df["Open"].iloc[0])
        curr = float(df["Close"].iloc[-1])
        high = float(df["High"].max())
        low = float(df["Low"].min())
        vol = int(df["Volume"].sum())
        change = ((curr - open_p) / open_p) * 100
        # Day High se kitni duri
        dist_high = ((high - curr) / high) * 100 if high > 0 else 100
        data_list.append({"Symbol": name, "Price": round(curr,2), "Open": round(open_p,2), "High": round(high,2), "Low": round(low,2), "Change %": round(change,2), "Volume": vol, "Dist_High_%": round(dist_high,2)})
    except: continue

df_final = pd.DataFrame(data_list)

if not df_final.empty:
    # Volume ka average nikal ke High Volume check karenge
    avg_vol = df_final["Volume"].median()
    
    signals = []
    reasons = []
    for _, row in df_final.iterrows():
        ch = row["Change %"]
        vol = row["Volume"]
        dist = row["Dist_High_%"]
        high_vol = vol > avg_vol * 1.2

        if ch >= 1.5 and high_vol and dist < 0.5:
            signals.append("🟢 STRONG BUY")
            reasons.append(f"Top Gainer +{ch}% | High Volume | Day High ke paas hai")
        elif ch >= 1.5 and high_vol:
            signals.append("🟢 BUY")
            reasons.append(f"+{ch}% up hai | Volume strong hai | Momentum me hai")
        elif ch >= 0.8 and high_vol:
            signals.append("🟡 WATCH")
            reasons.append(f"+{ch}% up hai | Volume aa raha hai | Confirm hone do")
        elif ch >= 0.5:
            signals.append("🟡 WATCH")
            reasons.append(f"+{ch}% up hai | Volume kam hai | Wait karo")
        elif ch >= -0.5:
            signals.append("⚪ NEUTRAL")
            reasons.append(f"Sideways hai {ch}% | Koi clear move nahi")
        elif ch < -1.5:
            signals.append("🔴 AVOID / SELL")
            reasons.append(f"{ch}% down hai | Gir raha hai | Pakadna mat")
        else:
            signals.append("🔴 AVOID")
            reasons.append(f"{ch}% down hai | Weak hai")

    df_final["Signal"] = signals
    df_final["Reason"] = reasons
    df_final = df_final.sort_values("Change %", ascending=False)
    df_final = df_final.drop(columns=["Dist_High_%"])

c1,c2,c3,c4 = st.columns(4)
if not df_final.empty:
    c1.metric("Total", len(df_final))
    c2.metric("🟢 BUY", len(df_final[df_final["Signal"].str.contains("BUY")]))
    c3.metric("🟡 WATCH", len(df_final[df_final["Signal"].str.contains("WATCH")]))
    c4.metric("🔴 AVOID", len(df_final[df_final["Signal"].str.contains("AVOID")]))

st.subheader("🔥 Top 10 - Signal ke saath")
if not df_final.empty:
    st.dataframe(df_final.head(10), use_container_width=True)
    fig = px.bar(df_final.head(10), x="Symbol", y="Change %", color="Change %", color_continuous_scale=["red","yellow","green"])
    st.plotly_chart(fig, use_container_width=True)
    st.subheader("📋 Saare 50 Stocks - Signal + Reason")
    st.dataframe(df_final, use_container_width=True)
else:
    st.error("Market band hai. Monday 9:15 ko live dikhega.")

st.subheader("📈 Intraday Chart")
sel = st.selectbox("Stock chuno", list(stocks.keys()))
try:
    d = yf.download(stocks[sel], period="1d", interval="5m", progress=False, auto_adjust=False)
    if isinstance(d.columns, pd.MultiIndex): d.columns = d.columns.get_level_values(0)
    d = d.reset_index()
    fig2 = px.line(d, x="Datetime", y="Close", title=f"{sel} - Today 5-Min")
    st.plotly_chart(fig2, use_container_width=True)
except: st.write("Chart load nahi hua")

st.caption("Educational Only. Signal logic hai, guarantee nahi. Apna SL jarur lagao.")
