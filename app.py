import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from streamlit_autorefresh import st_autorefresh

st.set_page_config(page_title="NSE Scanner PRO MAX", layout="wide")
st_autorefresh(interval=60 * 1000, key="refresh")
st.title("NSE Intraday Scanner - PRO MAX")
st.caption("LIVE - Auto Refresh 60 sec")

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
st.markdown("### Stock Chuno - Full Analysis")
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
curr = float(today_df["Close"].iloc[-1])
vwap = float(today_df["VWAP"].iloc[-1])
rsi = float(today_df["RSI"].iloc[-1])
if pd.isna(rsi):
    rsi = 50
open_p = float(today_df["Open"].iloc[0])
ch = ((curr - open_p) / open_p) * 100
gap = ((open_p - prev_close) / prev_close) * 100
orb_h = float(today_df.head(3)["High"].max())
orb_l = float(today_df.head(3)["Low"].min())
first = today_df.iloc[0]
if float(first["Close"]) > float(first["Open"]):
    first_txt = "Green"
else:
    first_txt = "Red"
st.markdown("#### " + sel + " - " + str(round(curr, 2)) + " Rs (" + str(round(ch, 2)) + "%) | Gap: " + str(round(gap, 2)) + "% | 1st: " + first_txt)
m1, m2, m3, m4 = st.columns(4)
m1.metric("VWAP", round(vwap, 2))
m2.metric("RSI", round(rsi, 1))
m3.metric("Vol Spike", str(round(vol_ratio, 1)) + "x")
m4.metric("ORB / Kal High", str(round(orb_h, 2)) + " / " + str(round(prev_high, 2)))
st.markdown("**Buying / Selling Kab Karni Hai?**")
entry = round(curr, 2)
sl_buy = round(orb_h, 2)
risk = entry - sl_buy
if risk <= 0:
    risk = entry * 0.003
t1_buy = round(entry + risk * 1, 2)
t2_buy = round(entry + risk * 2, 2)
t3_buy = round(entry + risk * 3, 2)
entry_low_buy = round(orb_h, 2)
entry_high_buy = round(orb_h + risk * 0.5, 2)
sl_sell = round(orb_l, 2)
risk_s = sl_sell - entry
if risk_s <= 0:
    risk_s = entry * 0.003
t1_sell = round(entry - risk_s * 1, 2)
t2_sell = round(entry - risk_s * 2, 2)
t3_sell = round(entry - risk_s * 3, 2)
entry_low_sell = round(orb_l - risk_s * 0.5, 2)
entry_high_sell = round(orb_l, 2)
if curr > orb_h and curr > vwap and curr > prev_high and 50 < rsi < 70:
    st.success("JACKPOT BUY | ENTRY LO: " + str(entry_low_buy) + " se " + str(entry_high_buy) + " ke beech (ORB retest pe) | SL: " + str(sl_buy) + " ke neeche | T1 " + str(t1_buy) + " | T2 " + str(t2_buy) + " | T3 " + str(t3_buy) + " | RISK " + str(round(risk, 2)) + " Rs")
elif curr > orb_h and curr > vwap:
    st.success("BUY ZONE | ENTRY LO: " + str(entry_low_buy) + " se " + str(entry_high_buy) + " ke beech (ORB retest pe, bhaag ke mat lo) | SL: " + str(sl_buy) + " ke neeche lagao | T1 " + str(t1_buy) + " | T2 " + str(t2_buy) + " | T3 " + str(t3_buy) + " | RISK " + str(round(risk, 2)) + " Rs")
elif curr < orb_l and curr < vwap:
    st.error("SELL ZONE | ENTRY KARO: " + str(entry_low_sell) + " se " + str(entry_high_sell) + " ke beech (ORB Low retest pe) | SL: " + str(sl_sell) + " ke upar lagao | T1 " + str(t1_sell) + " | T2 " + str(t2_sell) + " | T3 " + str(t3_sell))
elif rsi >= 70:
    st.warning("OVERBOUGHT - RSI " + str(round(rsi, 1)) + " hai. VWAP " + str(round(vwap, 2)) + " pe aane do, abhi entry mat lo.")
elif curr < vwap:
    st.error("WEAK - VWAP " + str(round(vwap, 2)) + " ke neeche hai. Entry mat lo.")
else:
    st.info("ORB KE ANDAR - Abhi WAIT karo. Upar " + str(round(orb_h, 2)) + " tute toh BUY, neeche " + str(round(orb_l, 2)) + " tute toh SELL.")
fig = go.Figure(data=[go.Candlestick(x=today_df["Datetime"], open=today_df["Open"], high=today_df["High"], low=today_df["Low"], close=today_df["Close"], name="Candle")])
fig.add_trace(go.Scatter(x=today_df["Datetime"], y=today_df["VWAP"], line=dict(color="orange", width=2), name="VWAP"))
fig.add_trace(go.Scatter(x=today_df["Datetime"], y=today_df["EMA20"], line=dict(color="blue", width=1), name="EMA 20"))
fig.add_hline(y=orb_h, line_dash="dash", line_color="green", annotation_text="ORB High")
fig.add_hline(y=orb_l, line_dash="dash", line_color="red", annotation_text="ORB Low")
fig.add_hline(y=prev_high, line_dash="dot", line_color="purple", annotation_text="Kal High")
fig.add_hline(y=prev_low, line_dash="dot", line_color="purple", annotation_text="Kal Low")
fig.update_layout(title=sel + " - 5 Min Candle", xaxis_rangeslider_visible=False, height=460)
st.plotly_chart(fig, use_container_width=True)
st.caption("Educational Only. SL jarur lagao.")
