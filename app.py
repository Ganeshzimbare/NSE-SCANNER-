import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import streamlit.components.v1 as components
from streamlit_autorefresh import st_autorefresh

st.set_page_config(page_title="NSE Scanner PRO MAX", layout="wide")
st_autorefresh(interval=60 * 1000, key="refresh")
st.title("NSE Intraday Scanner - PRO MAX - SAB KUCH")
st.caption("LIVE - Auto Refresh 60 sec | SL = Swing + ATR | Target = ATR + Resistance + Fib")

st.sidebar.markdown("### Paisa Setting")
capital = st.sidebar.number_input("Total Capital Rs", value=50000, step=5000)
risk_pct = st.sidebar.slider("Ek Trade me Risk %", 0.5, 2.0, 1.0)
risk_money = capital * risk_pct / 100
st.sidebar.info("Ek trade me max loss: " + str(round(risk_money, 0)) + " Rs")

nifty_df = yf.download("^NSEI", period="2d", interval="5m", progress=False, auto_adjust=False)
nifty_trend = "SIDEWAYS"
nifty_ch = 0
if not nifty_df.empty:
    if isinstance(nifty_df.columns, pd.MultiIndex):
        nifty_df.columns = nifty_df.columns.get_level_values(0)
    nifty_df = nifty_df.reset_index()
    nifty_df["Date"] = pd.to_datetime(nifty_df["Datetime"]).dt.date
    n_today = nifty_df["Date"].iloc[-1]
    n_today_df = nifty_df[nifty_df["Date"] == n_today]
    n_open = float(n_today_df["Open"].iloc[0])
    n_curr = float(n_today_df["Close"].iloc[-1])
    n_vwap = (n_today_df["Close"] * n_today_df["Volume"]).cumsum() / n_today_df["Volume"].cumsum()
    n_vwap_val = float(n_vwap.iloc[-1])
    nifty_ch = ((n_curr - n_open) / n_open) * 100
    if n_curr > n_vwap_val and nifty_ch > 0.2:
        nifty_trend = "UP - Sirf BUY lo"
    elif n_curr < n_vwap_val and nifty_ch < -0.2:
        nifty_trend = "DOWN - Sirf SELL lo"
    else:
        nifty_trend = "SIDEWAYS - Chhota trade lo"
    if "UP" in nifty_trend:
        st.success("NIFTY 50: " + str(round(n_curr, 1)) + " (" + str(round(nifty_ch, 2)) + "%) | Trend: " + nifty_trend + " | VWAP: " + str(round(n_vwap_val, 1)))
    elif "DOWN" in nifty_trend:
        st.error("NIFTY 50: " + str(round(n_curr, 1)) + " (" + str(round(nifty_ch, 2)) + "%) | Trend: " + nifty_trend + " | VWAP: " + str(round(n_vwap_val, 1)))
    else:
        st.warning("NIFTY 50: " + str(round(n_curr, 1)) + " (" + str(round(nifty_ch, 2)) + "%) | Trend: " + nifty_trend)

stocks_list = []
stocks_list.append(["RELIANCE", "RELIANCE.NS"])
stocks_list.append(["HDFCBANK", "HDFCBANK.NS"])
stocks_list.append(["ICICIBANK", "ICICIBANK.NS"])
stocks_list.append(["INFY", "INFY.NS"])
stocks_list.append(["TCS", "TCS.NS"])
stocks_list.append(["BHARTIARTL", "BHARTIARTL.NS"])
stocks_list.append(["LT", "LT.NS"])
stocks_list.append(["ITC", "ITC.NS"])
stocks_list.append(["SBIN", "SBIN.NS"])
stocks_list.append(["KOTAKBANK", "KOTAKBANK.NS"])
stocks_list.append(["AXISBANK", "AXISBANK.NS"])
stocks_list.append(["BAJFINANCE", "BAJFINANCE.NS"])
stocks_list.append(["MARUTI", "MARUTI.NS"])
stocks_list.append(["M&M", "M&M.NS"])
stocks_list.append(["SUNPHARMA", "SUNPHARMA.NS"])
stocks_list.append(["TITAN", "TITAN.NS"])
stocks_list.append(["TATAMOTORS", "TATAMOTORS.NS"])
stocks_list.append(["TATASTEEL", "TATASTEEL.NS"])
stocks_list.append(["ONGC", "ONGC.NS"])
stocks_list.append(["ADANIENT", "ADANIENT.NS"])
stocks_list.append(["NTPC", "NTPC.NS"])
stocks_list.append(["POWERGRID", "POWERGRID.NS"])
stocks_list.append(["HINDALCO", "HINDALCO.NS"])
stocks_list.append(["JSWSTEEL", "JSWSTEEL.NS"])
stocks_list.append(["TATACONSUM", "TATACONSUM.NS"])
stocks_list.append(["HCLTECH", "HCLTECH.NS"])
stocks_list.append(["TECHM", "TECHM.NS"])
stocks_list.append(["WIPRO", "WIPRO.NS"])
stocks_list.append(["BEL", "BEL.NS"])
stocks_list.append(["TRENT", "TRENT.NS"])
stocks_list.append(["ASIANPAINT", "ASIANPAINT.NS"])
stocks_list.append(["ULTRACEMCO", "ULTRACEMCO.NS"])
stocks_list.append(["COALINDIA", "COALINDIA.NS"])
stocks_list.append(["BPCL", "BPCL.NS"])
stocks_list.append(["CIPLA", "CIPLA.NS"])
stocks_list.append(["GRASIM", "GRASIM.NS"])
stocks_list.append(["ADANIPORTS", "ADANIPORTS.NS"])
stocks_list.append(["SUZLON", "SUZLON.NS"])
stocks_list.append(["YESBANK", "YESBANK.NS"])
stocks_list.append(["IRFC", "IRFC.NS"])
stocks_list.append(["RVNL", "RVNL.NS"])
stocks_list.append(["IREDA", "IREDA.NS"])
stocks_list.append(["IDEA", "IDEA.NS"])
stocks_list.append(["VEDL", "VEDL.NS"])
stocks_list.append(["JIOFIN", "JIOFIN.NS"])
stocks_list.append(["ZOMATO", "ETERNAL.NS"])
stocks_list.append(["PAYTM", "PAYTM.NS"])

def calc_rsi(series, period=14):
    delta = series.diff()
    gain = delta.where(delta > 0, 0).rolling(period).mean()
    loss = -delta.where(delta < 0, 0).rolling(period).mean()
    rs = gain / (loss + 1e-9)
    return 100 - (100 / (1 + rs))

def calc_atr(df, period=14):
    h = df["High"]
    l = df["Low"]
    c = df["Close"]
    prev_c = c.shift(1)
    tr1 = h - l
    tr2 = abs(h - prev_c)
    tr3 = abs(l - prev_c)
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    return tr.rolling(period).mean()

def get_pattern(df):
    if len(df) < 3:
        return "No Pattern"
    c0 = df.iloc[-1]
    c1 = df.iloc[-2]
    o0 = float(c0["Open"])
    cl0 = float(c0["Close"])
    hi0 = float(c0["High"])
    lo0 = float(c0["Low"])
    o1 = float(c1["Open"])
    cl1 = float(c1["Close"])
    body0 = abs(cl0 - o0)
    body1 = abs(cl1 - o1)
    rng0 = hi0 - lo0
    if rng0 == 0:
        return "No Pattern"
    upper_wick = hi0 - max(o0, cl0)
    lower_wick = min(o0, cl0) - lo0
    if cl0 > o1 and o0 < cl1 and cl0 > o1 and body0 > body1:
        return "Bullish Engulfing - STRONG BUY Pattern"
    if cl0 < o1 and o0 > cl1 and cl0 < o1 and body0 > body1:
        return "Bearish Engulfing - STRONG SELL Pattern"
    if lower_wick > body0 * 2 and upper_wick < body0 * 0.5 and cl0 > o0:
        return "Hammer - Bottom se Reversal"
    if upper_wick > body0 * 2 and lower_wick < body0 * 0.5 and cl0 < o0:
        return "Shooting Star - Upar se Girne wala"
    if body0 < rng0 * 0.15:
        return "Doji - Confusion, Ruko"
    if cl0 > o0 and cl1 > float(c1["Open"]) and cl0 > cl1:
        return "2 Green Candle - Momentum UP"
    if cl0 < o0 and cl1 < float(c1["Open"]) and cl0 < cl1:
        return "2 Red Candle - Momentum DOWN"
    return "No Clear Pattern"

data_list = []
for item in stocks_list:
    name = item[0]
    symbol = item[1]
    df = yf.download(symbol, period="5d", interval="5m", progress=False, auto_adjust=False)
    if df.empty:
        continue
    if len(df) < 10:
        continue
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    df = df.reset_index()
    df["Date"] = pd.to_datetime(df["Datetime"]).dt.date
    today = df["Date"].iloc[-1]
    mask_today = df["Date"] == today
    today_df = df[mask_today].copy()
    mask_prev = df["Date"] < today
    prev_df = df[mask_prev]
    if today_df.empty:
        continue
    if prev_df.empty:
        continue
    prev_last = prev_df["Date"].iloc[-1]
    mask_prevday = prev_df["Date"] == prev_last
    prev_day = prev_df[mask_prevday]
    prev_close = float(prev_df["Close"].iloc[-1])
    prev_high = float(prev_day["High"].max())
    prev_low = float(prev_day["Low"].min())
    prev_vol = int(prev_day["Volume"].sum())
    open_p = float(today_df["Open"].iloc[0])
    curr = float(today_df["Close"].iloc[-1])
    vol = int(today_df["Volume"].sum())
    change = ((curr - open_p) / open_p) * 100
    gap = ((open_p - prev_close) / prev_close) * 100
    orb_df = today_df.head(3)
    orb_high = float(orb_df["High"].max())
    orb_low = float(orb_df["Low"].min())
    orb_status = "Inside"
    if curr > orb_high:
        orb_status = "ORB UP"
    elif curr < orb_low:
        orb_status = "ORB DOWN"
    pdh_status = ""
    if curr > prev_high:
        pdh_status = "PDH BREAK"
    elif curr < prev_low:
        pdh_status = "PDL BREAK"
    vol_ratio = vol / (prev_vol + 1)
    if vol_ratio >= 2.5:
        vol_txt = str(round(vol_ratio, 1)) + "x HOT"
    elif vol_ratio >= 1.5:
        vol_txt = str(round(vol_ratio, 1)) + "x GOOD"
    elif vol_ratio >= 1.0:
        vol_txt = str(round(vol_ratio, 1)) + "x"
    else:
        vol_txt = str(round(vol_ratio, 1)) + "x LOW"
    first = today_df.iloc[0]
    if float(first["Close"]) > float(first["Open"]):
        first_txt = "Green"
    elif float(first["Close"]) < float(first["Open"]):
        first_txt = "Red"
    else:
        first_txt = "Doji"
    rsi_s = calc_rsi(today_df["Close"])
    rsi = float(rsi_s.iloc[-1])
    if pd.isna(rsi):
        rsi = 50
    row = []
    row.append(name)
    row.append(round(curr, 2))
    row.append(round(change, 2))
    row.append(round(gap, 2))
    row.append(orb_status)
    row.append(pdh_status)
    row.append(vol_txt)
    row.append(round(vol_ratio, 2))
    row.append(first_txt)
    row.append(round(rsi, 1))
    row.append(vol)
    row.append(round(prev_high, 2))
    row.append(round(prev_low, 2))
    row.append(round(orb_high, 2))
    row.append(round(orb_low, 2))
    data_list.append(row)

cols = ["Symbol", "Price", "Change %", "Gap %", "ORB", "PDH", "Vol Spike", "VolRatio", "1st Candle", "RSI", "Volume", "PrevHigh", "PrevLow", "ORB_H", "ORB_L"]
df_final = pd.DataFrame(data_list, columns=cols)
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
        st.success("TOP GAINER: " + str(tg["Symbol"]) + " - " + str(tg["Change %"]) + "%")
    with t2:
        tl = df_final.iloc[-1]
        st.error("TOP LOSER: " + str(tl["Symbol"]) + " - " + str(tl["Change %"]) + "%")

st.markdown("### All Stocks - PRO MAX Signal")
if not df_final.empty:
    cols_show = ["Symbol", "Price", "Change %", "Gap %", "ORB", "PDH", "Vol Spike", "RSI", "1st Candle", "Signal", "Reason"]
    show = df_final[cols_show]
    st.dataframe(show, use_container_width=True, hide_index=True, height=550)
else:
    st.warning("Market band hai. Monday 9:15 ko live dikhega.")

st.divider()
st.markdown("### Stock Chuno - Full Technical Analysis")
all_names = []
for x in stocks_list:
    all_names.append(x[0])
default_stock = df_final.iloc[0]["Symbol"] if not df_final.empty else "RELIANCE"
sel_idx = all_names.index(default_stock)
sel = st.selectbox("Stock", all_names, index=sel_idx, label_visibility="collapsed")
sel_symbol = ""
for x in stocks_list:
    if x[0] == sel:
        sel_symbol = x[1]

d = yf.download(sel_symbol, period="5d", interval="5m", progress=False, auto_adjust=False)
if isinstance(d.columns, pd.MultiIndex):
    d.columns = d.columns.get_level_values(0)
d = d.reset_index()
d["Date"] = pd.to_datetime(d["Datetime"]).dt.date
today = d["Date"].iloc[-1]
mask_today2 = d["Date"] == today
today_df = d[mask_today2].copy()
mask_prev2 = d["Date"] < today
prev_df = d[mask_prev2]
prev_last2 = prev_df["Date"].iloc[-1]
mask_prevday2 = prev_df["Date"] == prev_last2
prev_day2 = prev_df[mask_prevday2]
prev_high = float(prev_day2["High"].max())
prev_low = float(prev_day2["Low"].min())
prev_close = float(prev_df["Close"].iloc[-1])
prev_vol = int(prev_day2["Volume"].sum())
curr_vol = int(today_df["Volume"].sum())
vol_ratio = curr_vol / (prev_vol + 1)
today_df["VWAP"] = (today_df["Close"] * today_df["Volume"]).cumsum() / today_df["Volume"].cumsum()
today_df["RSI"] = calc_rsi(today_df["Close"])
today_df["EMA20"] = today_df["Close"].ewm(span=20).mean()
today_df["EMA50"] = today_df["Close"].ewm(span=50).mean()
today_df["ATR"] = calc_atr(today_df)
curr = float(today_df["Close"].iloc[-1])
vwap = float(today_df["VWAP"].iloc[-1])
rsi = float(today_df["RSI"].iloc[-1])
if pd.isna(rsi):
    rsi = 50
ema20 = float(today_df["EMA20"].iloc[-1])
ema50 = float(today_df["EMA50"].iloc[-1])
atr = float(today_df["ATR"].iloc[-1])
if pd.isna(atr):
    atr = curr * 0.005
open_p = float(today_df["Open"].iloc[0])
ch = ((curr - open_p) / open_p) * 100
gap = ((open_p - prev_close) / prev_close) * 100
orb_h = float(today_df.head(3)["High"].max())
orb_l = float(today_df.head(3)["Low"].min())
last10 = today_df.tail(10)
swing_low = float(last10["Low"].min())
swing_high = float(last10["High"].max())
pattern = get_pattern(today_df)
first = today_df.iloc[0]
if float(first["Close"]) > float(first["Open"]):
    first_txt = "Green"
else:
    first_txt = "Red"
st.markdown("#### " + sel + " - " + str(round(curr, 2)) + " Rs (" + str(round(ch, 2)) + "%) | Gap: " + str(round(gap, 2)) + "% | 1st: " + first_txt)
m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("VWAP", round(vwap, 2))
m2.metric("RSI", round(rsi, 1))
m3.metric("ATR", round(atr, 2))
m4.metric("EMA 20/50", str(round(ema20, 1)) + " / " + str(round(ema50, 1)))
m5.metric("Vol Spike", str(round(vol_ratio, 1)) + "x")
st.info("Candlestick Pattern: " + pattern + " | Nifty Trend: " + nifty_trend)
st.info("Swing Low (10 candle): " + str(round(swing_low, 2)) + " | Swing High: " + str(round(swing_high, 2)) + " | ORB: " + str(round(orb_l, 2)) + " - " + str(round(orb_h, 2)) + " | Kal High/Low: " + str(round(prev_high, 2)) + " / " + str(round(prev_low, 2)))
st.markdown("**Smart SL + Entry + Smart Target + Quantity - Sab Technical Based**")
entry = round(curr, 2)
sl_buy_tech = round(min(swing_low, orb_l) - atr * 0.2, 2)
risk_buy = entry - sl_buy_tech
if risk_buy <= 0:
    risk_buy = atr * 1.5
    sl_buy_tech = round(entry - risk_buy, 2)
qty_buy = int(risk_money / risk_buy) if risk_buy > 0 else 0
amt_buy = round(qty_buy * entry, 0)
orb_range = orb_h - orb_l
if orb_range <= 0:
    orb_range = atr
t1_buy = round(entry + atr * 1.5, 2)
t1_buy_label = "ATR x 1.5"
if prev_high > entry and prev_high < t1_buy + atr:
    t1_buy = round(prev_high, 2)
    t1_buy_label = "Kal High (Resistance)"
t2_buy = round(t1_buy + atr * 1.5, 2)
t2_buy_label = "T1 + ATR x 1.5"
fib_buy = round(entry + risk_buy * 1.618, 2)
if fib_buy > t2_buy:
    t2_buy = fib_buy
    t2_buy_label = "Fib 1.618"
t3_buy = round(t2_buy + orb_range, 2)
t3_buy_label = "T2 + ORB Range"
rr1 = round((t1_buy - entry) / risk_buy, 2)
rr2 = round((t2_buy - entry) / risk_buy, 2)
rr3 = round((t3_buy - entry) / risk_buy, 2)
sl_sell_tech = round(max(swing_high, orb_h) + atr * 0.2, 2)
risk_sell = sl_sell_tech - entry
if risk_sell <= 0:
    risk_sell = atr * 1.5
    sl_sell_tech = round(entry + risk_sell, 2)
qty_sell = int(risk_money / risk_sell) if risk_sell > 0 else 0
amt_sell = round(qty_sell * entry, 0)
t1_sell = round(entry - atr * 1.5, 2)
t1_sell_label = "ATR x 1.5"
if prev_low < entry and prev_low > t1_sell - atr:
    t1_sell = round(prev_low, 2)
    t1_sell_label = "Kal Low (Support)"
t2_sell = round(t1_sell - atr * 1.5, 2)
t2_sell_label = "T1 - ATR x 1.5"
fib_sell = round(entry - risk_sell * 1.618, 2)
if fib_sell < t2_sell:
    t2_sell = fib_sell
    t2_sell_label = "Fib 1.618"
t3_sell = round(t2_sell - orb_range, 2)
t3_sell_label = "T2 - ORB Range"
rr1_s = round((entry - t1_sell) / risk_sell, 2)
rr2_s = round((entry - t2_sell) / risk_sell, 2)
rr3_s = round((entry - t3_sell) / risk_sell, 2)
is_bull_pattern = "Bullish" in pattern or "Hammer" in pattern or "Momentum UP" in pattern
is_bear_pattern = "Bearish" in pattern or "Shooting" in pattern or "Momentum DOWN" in pattern
nifty_ok_buy = "DOWN" not in nifty_trend
nifty_ok_sell = "UP" not in nifty_trend
if curr > orb_h and curr > vwap and curr > ema20 and is_bull_pattern and nifty_ok_buy:
    st.success("JACKPOT BUY | ENTRY: " + str(round(orb_h, 2)) + " retest pe | SL: " + str(sl_buy_tech) + " | QTY: " + str(qty_buy) + " share (Rs " + str(amt_buy) + " lagenge, Loss max " + str(round(risk_money, 0)) + " Rs) | T1 " + str(t1_buy) + " (" + t1_buy_label + ", RR " + str(rr1) + ") | T2 " + str(t2_buy) + " (" + t2_buy_label + ", RR " + str(rr2) + ") | T3 " + str(t3_buy) + " (" + t3_buy_label + ", RR " + str(rr3) + ")")
elif curr > orb_h and curr > vwap and nifty_ok_buy:
    st.success("BUY ZONE | ENTRY: " + str(round(orb_h, 2)) + " retest pe | SL: " + str(sl_buy_tech) + " | QTY: " + str(qty_buy) + " share (Rs " + str(amt_buy) + ") | T1 " + str(t1_buy) + " (" + t1_buy_label + ") | T2 " + str(t2_buy) + " (" + t2_buy_label + ") | T3 " + str(t3_buy) + " (" + t3_buy_label + ") | Pattern: " + pattern)
elif curr < orb_l and curr < vwap and is_bear_pattern and nifty_ok_sell:
    st.error("STRONG SELL | ENTRY: " + str(round(orb_l, 2)) + " retest pe | SL: " + str(sl_sell_tech) + " | QTY: " + str(qty_sell) + " share (Rs " + str(amt_sell) + ") | T1 " + str(t1_sell) + " (" + t1_sell_label + ", RR " + str(rr1_s) + ") | T2 " + str(t2_sell) + " (" + t2_sell_label + ", RR " + str(rr2_s) + ") | T3 " + str(t3_sell) + " (" + t3_sell_label + ", RR " + str(rr3_s) + ")")
elif curr < orb_l and curr < vwap and nifty_ok_sell:
    st.error("SELL ZONE | ENTRY: " + str(round(orb_l, 2)) + " retest pe | SL: " + str(sl_sell_tech) + " | QTY: " + str(qty_sell) + " share | T1 " + str(t1_sell) + " (" + t1_sell_label + ") | T2 " + str(t2_sell) + " (" + t2_sell_label + ") | T3 " + str(t3_sell) + " (" + t3_sell_label + ") | Pattern: " + pattern)
elif "DOWN" in nifty_trend and curr > orb_h:
    st.warning("NIFTY DOWN hai, isliye BUY mat lo chahe stock up dikh raha ho. SELL ka wait karo.")
elif "UP" in nifty_trend and curr < orb_l:
    st.warning("NIFTY UP hai, isliye SELL mat lo. BUY ka wait karo.")
elif "Doji" in pattern:
    st.warning("DOJI hai - Market confuse hai. Abhi NO TRADE.")
elif rsi >= 70:
    st.warning("OVERBOUGHT - RSI " + str(round(rsi, 1)) + " hai. VWAP " + str(round(vwap, 2)) + " pe aane do.")
elif curr < vwap:
    st.error("WEAK - VWAP " + str(round(vwap, 2)) + " ke neeche hai. Entry mat lo.")
else:
    st.info("ORB KE ANDAR - WAIT karo. Upar " + str(round(orb_h, 2)) + " tute toh BUY, SL " + str(sl_buy_tech) + " QTY " + str(qty_buy) + " T1 " + str(t1_buy) + " | Neeche " + str(round(orb_l, 2)) + " tute toh SELL, SL " + str(sl_sell_tech) + " QTY " + str
