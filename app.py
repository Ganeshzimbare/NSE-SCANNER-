import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np

st.set_page_config(page_title="NSE Scanner - Intraday Help", layout="wide")
st.title("📈 NSE Intraday Scanner")

st.info("Saturday ko market band hai, isiliye Friday ka data dikhega. Monday 9:15 ko live ho jayega.")

# --- TERA PURANA STOCK LIST - ISME CHANGE NAHI KIYA ---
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
            vol = df['Volume']
            ltp = float(close.iloc[-1])

            # --- PURANA CALCULATION - SAME ---
            tr = pd.concat([high - low, (high - close.shift()).abs(), (low - close.shift()).abs()], axis=1).max(axis=1)
            atr = float(tr.rolling(14).mean().iloc[-1])
            delta = close.diff()
            gain = delta.where(delta > 0, 0).rolling(14).mean()
            loss = -delta.where(delta < 0, 0).rolling(14).mean()
            rs = gain / loss
            rsi = float(100 - (100 / (1 + rs.iloc[-1])))
            vwap = float(((close * vol).sum() / vol.sum()))

            if ltp > vwap and rsi > 50:
                signal = "Buy"
            elif ltp < vwap and rsi < 50:
                signal = "Sell"
            else:
                signal = "Watch"

            # --- NAYA ADD KIYA - INTRADAY HELP ---
            # 1. EMA 9 / 20
            ema9 = float(close.ewm(span=9).mean().iloc[-1])
            ema20 = float(close.ewm(span=20).mean().iloc[-1])
            trend = "Uptrend" if ema9 > ema20 else "Downtrend"

            # 2. PDH / PDL - Kal ka High Low (pichle din ka last data se)
            # 5 din ke data me se kal ka din nikalna mushkil hai, isiliye pichle 30 candle ka High Low le rahe hai approx
            pdh = float(high.iloc[-30:-15].max()) if len(high) > 30 else float(high.max())
            pdl = float(low.iloc[-30:-15].min()) if len(low) > 30 else float(low.min())

            # 3. Pivot / R1 / S1
            pivot = (pdh + pdl + float(close.iloc[-16])) / 3 if len(close) > 16 else (pdh + pdl + ltp)/3
            r1 = (2 * pivot) - pdl
            s1 = (2 * pivot) - pdh

            # 4. ORB - Aaj ke pehle 2 candle ka High Low
            orb_high = float(high.iloc[-16:-14].max()) if len(high) > 16 else float(high.max())
            orb_low = float(low.iloc[-16:-14].min()) if len(low) > 16 else float(low.min())

            # 5. Gap %
            prev_close = float(close.iloc[-16]) if len(close) > 16 else float(close.iloc[0])
            gap = ((float(df['Open'].iloc[-16]) - prev_close) / prev_close * 100) if len(df) > 16 else 0

            # 6. Volume Spike
            avg_vol = float(vol.rolling(20).mean().iloc[-1])
            vol_spike = "🔥 High" if float(vol.iloc[-1]) > avg_vol * 1.5 else "Normal"

            # 7. Change %
            change = float(((ltp - prev_close) / prev_close) * 100)

            rows.append({
                "Stock": sym.replace(".NS",""),
                "Price": round(ltp, 2),
                "Change %": round(change, 2),
                "Gap %": round(gap, 2),
                "VWAP": round(vwap, 2),
                "RSI": round(rsi, 1),
                "ATR": round(atr, 2),
                "EMA 9": round(ema9, 2),
                "EMA 20": round(ema20, 2),
                "Trend": trend,
                "PDH": round(pdh, 2),
                "PDL": round(pdl, 2),
                "Pivot": round(pivot, 2),
                "R1": round(r1, 2),
                "S1": round(s1, 2),
                "ORB High": round(orb_high, 2),
                "ORB Low": round(orb_low, 2),
                "Volume": vol_spike,
                "Signal": signal,
                "_ltp": ltp, "_atr": atr
            })
        except:
            continue
    return pd.DataFrame(rows)

df = get_data()
if df.empty:
    st.error("Data nahi aaya, Reboot karke dobara try kar")
    st.stop()

# --- ADD: TOP GAINER / LOSER ---
cA, cB = st.columns(2)
tg = df.loc[df['Change %'].idxmax()]
tl = df.loc[df['Change %'].idxmin()]
cA.success(f"🏆 Top Gainer: {tg['Stock']} - {tg['Change %']}%")
cB.error(f"📉 Top Loser: {tl['Stock']} - {tl['Change %']}%")

# --- TERA PURANA SCANNER TABLE - SAME + NAYE COLUMNS ADD ---
st.subheader("Intraday Scanner - Top 30")
st.dataframe(df[["Stock","Price","Change %","Gap %","VWAP","RSI","ATR","EMA 9","EMA 20","Trend","Volume","Signal"]].sort_values("Change %", ascending=False), use_container_width=True, hide_index=True)

st.markdown("---")
st.subheader("🎯 Stock Detail & Intraday Levels")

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

# --- ADD: LEVELS TABLE ---
st.markdown("#### 📊 Aaj Ke Levels - Intraday Help")
lc1, lc2, lc3, lc4 = st.columns(4)
lc1.metric("PDH", f"{row['PDH']:.2f}")
lc1.metric("PDL", f"{row['PDL']:.2f}")
lc2.metric("Pivot", f"{row['Pivot']:.2f}")
lc2.metric("Gap %", f"{row['Gap %']:.2f}%")
lc3.metric("ORB High", f"{row['ORB High']:.2f}")
lc3.metric("ORB Low", f"{row['ORB Low']:.2f}")
lc4.metric("R1 (Target)", f"{row['R1']:.2f}")
lc4.metric("S1 (Target)", f"{row['S1']:.2f}")

st.caption(f"Trend: {row['Trend']} | EMA 9: {row['EMA 9']} | EMA 20: {row['EMA 20']} | Volume: {row['Volume']}")

# --- ADD: SIMPLE SL / T1 / T2 / T3 - PURANE ME CHANGE NAHI, SIRF NEECHe ADD ---
st.markdown("---")
st.subheader("🛑 Simple SL / 🎯 Targets - Normal Wala")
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
    sl = ltp - (1.5 * atr)
    t1 = ltp + (1 * atr)
    t2 = ltp + (2 * atr)
    t3 = ltp + (3 * atr)
    st.warning(f"WATCH - Abhi wait karo, Buy ya Sell confirm hone do")

a, b, c, d = st.columns(4)
a.metric("🛑 SL", f"{sl:.2f}")
b.metric("🎯 T1", f"{t1:.2f}")
c.metric("🎯 T2", f"{t2:.2f}")
d.metric("🎯 T3", f"{t3:.2f}")

st.caption("Formula: SL = 1.5 x ATR | T1 = 1 x ATR | T2 = 2 x ATR | T3 = 3 x ATR | Sirf educational purpose ke liye")
