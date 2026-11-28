import streamlit as st
import yfinance as yf
import pandas as pd

st.set_page_config(page_title="NSE Scanner Pro", layout="wide")
st.title("📈 NSE Intraday Scanner - Pro")

stocks = ["RELIANCE.NS","HDFCBANK.NS","TCS.NS","INFY.NS","ICICIBANK.NS","SBIN.NS","ITC.NS","LT.NS","TITAN.NS","TATAMOTORS.NS","BEL.NS","HCLTECH.NS","CIPLA.NS","ONGC.NS","POWERGRID.NS","NTPC.NS","COALINDIA.NS","TATASTEEL.NS","JSWSTEEL.NS","ADANIENT.NS"]

@st.cache_data(ttl=300)
def get_data():
    rows = []
    for sym in stocks:
        try:
            df = yf.download(sym, period="5d", interval="15m", progress=False, auto_adjust=True)
            if df.empty or len(df) < 20: continue
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)
            close, high, low, vol = df['Close'], df['High'], df['Low'], df['Volume']
            ltp = float(close.iloc[-1])
            tr = pd.concat([high-low, (high-close.shift()).abs(), (low-close.shift()).abs()], axis=1).max(axis=1)
            atr = float(tr.rolling(14).mean().iloc[-1])
            delta = close.diff()
            gain = delta.where(delta>0,0).rolling(14).mean()
            loss = -delta.where(delta<0,0).rolling(14).mean()
            rsi = float(100 - (100/(1+gain/loss.iloc[-1]))) if loss.iloc[-1]!=0 else 50
            vwap = float(((close*vol).sum()/vol.sum()))
            ema9 = float(close.ewm(span=9).mean().iloc[-1])
            ema20 = float(close.ewm(span=20).mean().iloc[-1])
            prev_close = float(close.iloc[-16]) if len(close)>16 else float(close.iloc[0])
            change = ((ltp-prev_close)/prev_close)*100
            pdh = float(high.iloc[-30:-15].max()) if len(high)>30 else float(high.max())
            pdl = float(low.iloc[-30:-15].min()) if len(low)>30 else float(low.min())
            orb_high = float(high.iloc[-16:-14].max()) if len(high)>16 else float(high.max())
            orb_low = float(low.iloc[-16:-14].min()) if len(low)>16 else float(low.min())

            # --- SIGNAL + REASON - YAHI MAIN HAI ---
            if ltp > vwap and ltp > ema9 and rsi > 50:
                signal = "BUY 🟢"
                reason = f"Price VWAP ({vwap:.0f}) ke upar hai + EMA 9 upar hai + RSI {rsi:.0f} strong hai"
            elif ltp < vwap and ltp < ema9 and rsi < 50:
                signal = "SELL 🔴"
                reason = f"Price VWAP ({vwap:.0f}) ke neeche hai + EMA 9 neeche hai + RSI {rsi:.0f} weak hai"
            elif ltp > orb_high:
                signal = "BUY 🟢"
                reason = f"ORB High ({orb_high:.0f}) tod diya, momentum upar ka hai"
            elif ltp < orb_low:
                signal = "SELL 🔴"
                reason = f"ORB Low ({orb_low:.0f}) tod diya, momentum neeche ka hai"
            else:
                signal = "WAIT 🟡"
                reason = f"Price VWAP ({vwap:.0f}) ke paas atka hai, clear trend nahi hai, wait karo"

            # SL / TARGET - NORMAL
            if "BUY" in signal:
                sl, t1, t2 = ltp - 1.5*atr, ltp + 1*atr, ltp + 2*atr
            elif "SELL" in signal:
                sl, t1, t2 = ltp + 1.5*atr, ltp - 1*atr, ltp - 2*atr
            else:
                sl, t1, t2 = ltp - 1.5*atr, ltp + 1*atr, ltp - 1*atr

            rows.append({"Stock":sym.replace(".NS",""), "Price":round(ltp,2), "Change %":round(change,2), "Signal":signal, "Reason":reason, "VWAP":round(vwap,2), "ORB High":round(orb_high,2), "ORB Low":round(orb_low,2), "PDH":round(pdh,2), "PDL":round(pdl,2), "SL":round(sl,2), "T1":round(t1,2), "T2":round(t2,2), "_ltp":ltp, "_atr":atr})
        except: continue
    return pd.DataFrame(rows)

df = get_data()
if df.empty:
    st.error("Data nahi aaya, Reboot karo"); st.stop()

# --- UPAR - TOP 2 HI ---
g, l = st.columns(2)
tg = df.loc[df['Change %'].idxmax()]; tl = df.loc[df['Change %'].idxmin()]
g.success(f"🏆 Gainer: {tg['Stock']} {tg['Change %']}%"); l.error(f"📉 Loser: {tl['Stock']} {tl['Change %']}%")

# --- SCANNER - SIRF IMPORTANT COLUMN ---
st.subheader("Scanner - Sab Ek Saath")
st.dataframe(df[["Stock","Price","Change %","Signal","SL","T1","T2"]].sort_values("Change %", ascending=False), use_container_width=True, hide_index=True)

st.markdown("---")

# --- DETAIL - SAB EK SCREEN PE ---
st.subheader("🎯 Selected Stock - Full Detail")
sel = st.selectbox("Stock Chuno", df["Stock"].tolist())
r = df[df["Stock"]==sel].iloc[0]

# Signal + Reason - SABSE BADA
if "BUY" in r["Signal"]:
    st.success(f"### {r['Signal']} - {sel} @ {r['Price']}")
elif "SELL" in r["Signal"]:
    st.error(f"### {r['Signal']} - {sel} @ {r['Price']}")
else:
    st.warning(f"### {r['Signal']} - {sel} @ {r['Price']}")
st.info(f"**Kyu?** {r['Reason']}")

# Entry / SL / T1 / T2 - 4 BOX
c1,c2,c3,c4 = st.columns(4)
c1.metric("Entry", f"{r['Price']:.2f}")
c2.metric("🛑 SL", f"{r['SL']:.2f}")
c3.metric("🎯 T1", f"{r['T1']:.2f}")
c4.metric("🎯 T2", f"{r['T2']:.2f}")

# Sirf 2 Level - VWAP + ORB
c5,c6,c7 = st.columns(3)
c5.metric("VWAP", f"{r['VWAP']:.2f}")
c6.metric("ORB High", f"{r['ORB High']:.2f}")
c7.metric("ORB Low", f"{r['ORB Low']:.2f}")

st.caption("Kal ke Level: PDH "+str(r['PDH'])+" | PDL "+str(r['PDL'])+" | Formula: SL 1.5x ATR, T1 1x ATR, T2 2x ATR | Educational Only")
