import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np

st.set_page_config(page_title="NSE Scanner - Simple SL Target", layout="wide")
st.title("📈 NSE Intraday Scanner - Simple SL / Target")

st.info("Saturday ko market band hai, isiliye Friday ka data dikhega. Monday 9:15 ko live ho jayega.")

# NIFTY 50 ke kuch main stocks
stocks = ["RELIANCE.NS","HDFCBANK.NS","TCS.NS","INFY.NS","ICICIBANK.NS","SBIN.NS","ITC.NS","LT.NS","TITAN.NS","TATAMOTORS.NS","BEL.NS","HCLTECH.NS","CIPLA.NS","ONGC.NS","POWERGRID.NS","NTPC.NS","COALINDIA.NS","TATASTEEL.NS","JSWSTEEL.NS","ADANIENT.NS"]

@st.cache_data(ttl=300)
def get_data():
    rows = []
    for sym in stocks:
        try:
            df = yf.download(sym, period="5d", interval="15m", progress=False, auto_adjust=True)
            if df.empty or len(df) < 20:
                continue
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)
            close = df['Close']
            high = df['High']
            low = df['Low']
            ltp = float(close.iloc[-1])
            prev_close = float(close.iloc[-2]) if len(close) > 1 else ltp
            change = ((ltp - prev_close) / prev_close) * 100

            # ATR 14
            tr = pd.concat([high - low, (high - close.shift()).abs(), (low - close.shift()).abs()], axis=1).max(axis=1)
            atr = float(tr.rolling(14).mean().iloc[-1])

            # RSI 14
            delta = close.diff()
            gain = delta.where(delta > 0, 0).rolling(14).mean()
            loss = -delta.where(delta < 0, 0).rolling(14).mean()
            rs = gain / loss
            rsi = float(100 - (100 / (1 + rs.iloc[-1])))

            # VWAP
            vwap = float(((close * df['Volume']).sum() / df['Volume'].sum()))

            # Signal - Simple
            if ltp > vwap and rsi > 50:
                signal = "Buy"
            elif ltp < vwap and rsi < 50:
                signal = "Sell"
            else:
                signal = "Watch"

            rows.append({
                "Stock": sym.replace(".NS",""),
                "Price": round(ltp, 2),
                "Change %": round(change, 2),
                "VWAP": round(vwap, 2),
                "RSI": round(rsi, 1),
                "ATR": round(atr, 2),
                "Signal": signal,
                "_ltp": ltp,
                "_atr": atr
            })
        except:
            continue
    return pd.DataFrame(rows)

df = get_data()
if df.empty:
    st.error("Data nahi aaya, Reboot karke dobara try kar")
    st.stop()

# Top Gainer / Loser
colA, colB = st.columns(2)
top_gainer = df.loc[df['Change %'].idxmax()]
top_loser = df.loc[df['Change %'].idxmin()]
colA.success(f"🏆 Top Gainer: {top_gainer['Stock']} - {top_gainer['Change %']}%")
colB.error(f"📉 Top Loser: {top_loser['Stock']} - {top_loser['Change %']}%")

st.subheader("Intraday Scanner - Top 30")
st.dataframe(df[["Stock","Price","Change %","VWAP","RSI","ATR","Signal"]].sort_values("Change %", ascending=False), use_container_width=True, hide_index=True)

st.markdown("---")
st.subheader("🎯 Stock Detail & Simple Trade Setup")

selected = st.selectbox("Select Stock", df["Stock"].tolist())
row = df[df["Stock"] == selected].iloc[0]
ltp = float(row["_ltp"])
atr = float(row["_atr"])
signal = row["Signal"]

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Price", f"{ltp:.2f}")
c2.metric("VWAP", f"{row['VWAP']:.2f}")
c3.metric("RSI", f"{row['RSI']:.1f}")
c4.metric("ATR", f"{atr:.2f}")
c5.metric("Signal", signal)

st.markdown("### 🛑 SL / 🎯 Targets - Normal Wala")

if signal == "Buy":
    sl = ltp - (1.5 * atr)
    t1 = ltp + (1 * atr)
    t2 = ltp + (2 * atr)
    t3 = ltp + (3 * atr)
    st.success(f"BUY Setup - Entry: {ltp:.2f} ke upar")
elif signal == "Sell":
    sl = ltp + (1.5 * atr)
    t1 = ltp - (1 * atr)
    t2 = ltp - (2 * atr)
    t3 = ltp - (3 * atr)
    st.error(f"SELL Setup - Entry: {ltp:.2f} ke neeche")
else:
    # Watch me dono dikha do
    sl_buy = ltp - (1.5 * atr)
    t1_buy = ltp + (1 * atr)
    sl_sell = ltp + (1.5 * atr)
    t1_sell = ltp - (1 * atr)
    st.warning(f"WATCH - Buy hoga to SL {sl_buy:.2f}, Sell hoga to SL {sl_sell:.2f}")
    # Watch ke liye Buy wala default dikhate hai
    sl = sl_buy
    t1 = t1_buy
    t2 = ltp + (2 * atr)
    t3 = ltp + (3 * atr)

a, b, c, d = st.columns(4)
a.metric("🛑 SL", f"{sl:.2f}")
b.metric("🎯 T1", f"{t1:.2f}")
c.metric("🎯 T2", f"{t2:.2f}")
d.metric("🎯 T3", f"{t3:.2f}")

st.caption("Formula: SL = 1.5 x ATR | T1 = 1 x ATR | T2 = 2 x ATR | T3 = 3 x ATR | Sirf educational purpose ke liye")
