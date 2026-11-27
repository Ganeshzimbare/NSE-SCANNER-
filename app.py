import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="NSE Real Scanner", layout="wide")
st.title("📊 NSE Market Intelligence Dashboard")
st.subheader("Real NSE Stocks - Live Data")

st.warning("Educational Project Only. Not investment advice.")

symbols = {
    "RELIANCE": "RELIANCE.NS",
    "TCS": "TCS.NS",
    "INFY": "INFY.NS",
    "HDFCBANK": "HDFCBANK.NS",
    "SBIN": "SBIN.NS",
    "TATAMOTORS": "TATAMOTORS.NS",
    "ITC": "ITC.NS",
    "ONGC": "ONGC.NS",
    "TITAN": "TITAN.NS",
    "ADANIENT": "ADANIENT.NS",
}

min_change = st.slider("Minimum Price Change (%)", -5.0, 5.0, 0.0)

data_list = []
with st.spinner("Live price la raha hu..."):
    for name, sym in symbols.items():
        try:
            ticker = yf.Ticker(sym)
            hist = ticker.history(period="2d")
            if len(hist) >= 2:
                curr = hist['Close'].iloc[-1]
                prev = hist['Close'].iloc[-2]
                change = ((curr - prev) / prev) * 100
                data_list.append({"Symbol": name, "Price": round(float(curr), 2), "Change %": round(float(change), 2)})
        except:
            pass

if data_list:
    df = pd.DataFrame(data_list)
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Stocks", len(df))
    col2.metric("Positive Stocks", len(df[df['Change %'] > 0]))
    col3.metric("Scanner Status", "Active")

    st.subheader("🔍 Stock Scanner")
    filtered = df[df['Change %'] >= min_change]
    st.dataframe(filtered, use_container_width=True)

    st.subheader("📈 Price Change Chart")
    fig = px.bar(filtered, x="Symbol", y="Change %", color="Change %", color_continuous_scale="RdYlGn")
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("📈 RELIANCE - Last 30 Days Chart")
    try:
        rel = yf.Ticker("RELIANCE.NS").history(period="1mo")
        fig2 = px.line(rel, y="Close", title="RELIANCE Price")
        st.plotly_chart(fig2, use_container_width=True)
    except:
        st.write("Chart load nahi hua, refresh karo")
else:
    st.error("Data load nahi hua. 1 min baad refresh karo. Market band ho toh kal ka data dikhega.")

st.caption("NSE Scanner | Educational Project Only. Not investment advice.")
