import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="NSE Intraday Scanner", layout="wide")
st.title("⚡ NSE Intraday Scanner - Top 50")
st.warning("Market Hours: Mon-Fri 9:15 - 3:30 | Saturday-Sunday data nahi aayega")

# Top 50 + Momentum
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
    # Momentum wale
    "SUZLON": "SUZLON.NS", "YESBANK": "YESBANK.NS", "IRFC": "IRFC.NS", "RVNL": "RVNL.NS",
    "IREDA": "IREDA.NS", "IDEA": "IDEA.NS", "VEDL": "VEDL.NS", "JIOFIN": "JIOFIN.NS",
    "ZOMATO": "ETERNAL.NS", "PAYTM": "PAYTM.NS"
}

min_change = st.slider("Min Intraday Change %", -5.0, 5.0, 0.0)
show_only = st.checkbox("Sirf Positive wale dikhao")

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
        data_list.append({"Symbol": name, "Open": round(open_p,2), "Price": round(curr,2), "High": round(high,2), "Low": round(low,2), "Change %": round(change,2), "Volume": vol})
    except: continue

df_final = pd.DataFrame(data_list)
if not df_final.empty:
    df_final = df_final.sort_values("Change %", ascending=False)

c1,c2,c3 = st.columns(3)
c1.metric("Total Stocks", len(df_final))
c2.metric("Gainers", len(df_final[df_final["Change %"]>0]) if not df_final.empty else 0)
c3.metric("Losers", len(df_final[df_final["Change %"]<0]) if not df_final.empty else 0)

st.subheader("🔍 Intraday Scanner (5-Min)")
if not df_final.empty:
    filt = df_final[df_final["Change %"] >= min_change]
    if show_only: filt = filt[filt["Change %"]>0]
    st.dataframe(filt, use_container_width=True)
    fig = px.bar(filt, x="Symbol", y="Change %", color="Change %", color_continuous_scale=["red","green"])
    st.plotly_chart(fig, use_container_width=True)
else:
    st.error("Aaj market band hai (Saturday). Monday 9:15 ko live dikhega.")

# Ek stock ka intraday chart
st.subheader("📈 Intraday Chart - Koi ek stock chuno")
sel = st.selectbox("Stock", list(stocks.keys()))
try:
    d = yf.download(stocks[sel], period="1d", interval="5m", progress=False, auto_adjust=False)
    if isinstance(d.columns, pd.MultiIndex): d.columns = d.columns.get_level_values(0)
    d = d.reset_index()
    fig2 = px.line(d, x="Datetime", y="Close", title=f"{sel} - Today 5-Min Chart")
    st.plotly_chart(fig2, use_container_width=True)
except: st.write("Chart load nahi hua")

st.caption("Educational Project Only. Not investment advice.")
