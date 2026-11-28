import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import streamlit.components.v1 as components
from streamlit_autorefresh import st_autorefresh

st.set_page_config(
    page_title="NSE Intraday Scanner",
    layout="wide",
    page_icon="📈"
)
auto = st.sidebar.checkbox("Auto Refresh", value=True)
if auto:
    st_autorefresh(interval=60*1000, key="refresh")
st.markdown("## NSE Intraday Scanner")
st.markdown("ORB | VWAP | Pivot | RSI | MACD | Volume")
st.markdown("Top 30 Stocks | Auto Refresh 60s")
st.write("")
if "watchlist" not in st.session_state:
    st.session_state.watchlist = []
st.sidebar.markdown("### Risk Management")
capital = st.sidebar.number_input("Capital Rs", value=50000, step=5000)
risk_pct = st.sidebar.slider("Risk Per Trade", 0.5, 2.0, 1.0)
risk_money = capital * risk_pct / 100
st.sidebar.info("Max Loss: Rs " + str(round(risk_money)))
if st.sidebar.button("Refresh Data"):
    st.cache_data.clear()
    st.rerun()
st.sidebar.markdown("### Strategy")
st.sidebar.write("15 Min Opening Range")
st.sidebar.write("VWAP Trend Filter")
st.sidebar.write("PDH PDL Breakout")
st.sidebar.write("Pivot Points")
st.sidebar.write("ATR Based SL Target")

names_txt = """
RELIANCE
HDFCBANK
ICICIBANK
INFY
TCS
BHARTIARTL
LT
ITC
SBIN
KOTAKBANK
AXISBANK
BAJFINANCE
MARUTI
SUNPHARMA
TITAN
TATAMOTORS
TATASTEEL
ONGC
NTPC
POWERGRID
HINDALCO
JSWSTEEL
HCLTECH
TECHM
BEL
TRENT
ULTRACEMCO
COALINDIA
CIPLA
"""
names_list = names_txt.split()
stocks_list = []
for nm in names_list:
    sym = nm + ".NS"
    if nm == "M&M":
        sym = "M&M.NS"
    stocks_list.append([nm, sym])

def calc_rsi(series, period=14):
    delta = series.diff()
    up = delta.where(delta > 0, 0)
    up = up.rolling(period).mean()
    down = delta.where(delta < 0, 0)
    down = -down.rolling(period).mean()
    rs = up / (down + 0.000001)
    out = 100 - 100 / (1 + rs)
    return out

def calc_atr(df, period=14):
    h = df["High"]
    l = df["Low"]
    c = df["Close"]
    pc = c.shift(1)
    t1 = h - l
    t2 = abs(h - pc)
    t3 = abs(l - pc)
    tr = pd.concat([t1, t2, t3], axis=1)
    tr = tr.max(axis=1)
    return tr.rolling(period).mean()

def calc_macd(series):
    e12 = series.ewm(span=12).mean()
    e26 = series.ewm(span=26).mean()
    macd = e12 - e26
    sig = macd.ewm(span=9).mean()
    return macd, sig

def calc_pivots(high, low, close):
    piv = (high + low + close) / 3
    r1 = 2 * piv - low
    s1 = 2 * piv - high
    r2 = piv + (high - low)
    s2 = piv - (high - low)
    return piv, r1, s1, r2, s2

@st.cache_data(ttl=60)
def load_all():
    tickers = []
    for x in stocks_list:
        tickers.append(x[1])
    tick_str = " ".join(tickers)
    data = yf.download(tick_str, period="2d", interval="5m", group_by="ticker", progress=False, auto_adjust=False, threads=True)
    return data

@st.cache_data(ttl=60)
def load_nifty():
    data = yf.download("^NSEI", period="2d", interval="5m", progress=False, auto_adjust=False)
    return data

nifty_df = load_nifty()
nifty_trend = "Neutral"
nifty_ch = 0
n_curr = 0
n_vwap_val = 0
if not nifty_df.empty:
    if isinstance(nifty_df.columns, pd.MultiIndex):
        nifty_df.columns = nifty_df.columns.get_level_values(0)
    nifty_df = nifty_df.reset_index()
    nifty_df["Date"] = pd.to_datetime(nifty_df["Datetime"]).dt.date
    n_today = nifty_df["Date"].iloc[-1]
    n_today_df = nifty_df[nifty_df["Date"] == n_today]
    n_open = float(n_today_df["Open"].iloc[0])
    n_curr = float(n_today_df["Close"].iloc[-1])
    nv = n_today_df["Close"] * n_today_df["Volume"]
    nv_sum = float(nv.cumsum().iloc[-1])
    vol_sum = float(n_today_df["Volume"].cumsum().iloc[-1])
    n_vwap_val = n_curr
    if vol_sum != 0:
        n_vwap_val = nv_sum / vol_sum
    nifty_ch = (n_curr - n_open) / (n_open + 0.000001) * 100
    if n_curr > n_vwap_val and nifty_ch > 0.2:
        nifty_trend = "Bullish"
    if n_curr < n_vwap_val and nifty_ch < -0.2:
        nifty_trend = "Bearish"
    if n_curr >= n_vwap_val and nifty_ch <= 0.2:
        if n_curr <= n_vwap_val or nifty_ch >= -0.2:
            nifty_trend = "Sideways"

st.markdown("### Market Overview")
c1, c2, c3, c4 = st.columns(4)
c1.metric("NIFTY 50", round(n_curr, 2))
c2.metric("Nifty Change", round(nifty_ch, 2))
c3.metric("Nifty Trend", nifty_trend)
c4.metric("Nifty VWAP", round(n_vwap_val, 2))
with st.spinner("Loading Market Data..."):
    all_data = load_all()
    data_list = []
    for item in stocks_list:
        name = item[0]
        sym = item[1]
        try:
            if sym not in all_data.columns.get_level_values(0):
                continue
            df = all_data[sym].copy()
            df = df.dropna()
            if len(df) < 20:
                continue
            df = df.reset_index()
            df["Date"] = pd.to_datetime(df["Datetime"]).dt.date
            today = df["Date"].iloc[-1]
            tdf = df[df["Date"] == today].copy()
            pdf = df[df["Date"] < today]
            if tdf.empty or pdf.empty:
                continue
            p_last = pdf["Date"].iloc[-1]
            pday = pdf[pdf["Date"] == p_last]
            p_high = float(pday["High"].max())
            p_low = float(pday["Low"].min())
            p_close = float(pdf["Close"].iloc[-1])
            p_vol = int(pday["Volume"].sum())
            o = float(tdf["Open"].iloc[0])
            cur = float(tdf["Close"].iloc[-1])
            vol = int(tdf["Volume"].sum())
            chg = (cur - o) / (o + 0.000001) * 100
            gap = (o - p_close) / (p_close + 0.000001) * 100
            orb = tdf.head(3)
            orb_h = float(orb["High"].max())
            orb_l = float(orb["Low"].min())
            tdf["VWAP"] = tdf["Close"] * tdf["Volume"]
            tdf["VWAP"] = tdf["VWAP"].cumsum()
            tdf["VWAP"] = tdf["VWAP"] / (tdf["Volume"].cumsum() + 1)
            vwap = float(tdf["VWAP"].iloc[-1])
            tdf["RSI"] = calc_rsi(tdf["Close"])
            rsi = float(tdf["RSI"].iloc[-1])
            if pd.isna(rsi):
                rsi = 50
            tdf["EMA9"] = tdf["Close"].ewm(span=9).mean()
            tdf["EMA21"] = tdf["Close"].ewm(span=21).mean()
            ema9 = float(tdf["EMA9"].iloc[-1])
            ema21 = float(tdf["EMA21"].iloc[-1])
            tdf["ATR"] = calc_atr(tdf)
            atr = float(tdf["ATR"].iloc[-1])
            if pd.isna(atr):
                atr = cur * 0.005
            macd_s, sig_s = calc_macd(tdf["Close"])
            macd_v = float(macd_s.iloc[-1])
            piv, r1, s1, r2, s2 = calc_pivots(p_high, p_low, p_close)
            v_ratio = vol / (p_vol + 1)
            orb_st = "Inside ORB"
            if cur > orb_h:
                orb_st = "ORB Breakout Up"
            if cur < orb_l:
                orb_st = "ORB Breakdown"
            pdh_st = ""
            if cur > p_high:
                pdh_st = "Above PDH"
            if cur < p_low:
                pdh_st = "Below PDL"
            vwap_pos = "Above VWAP"
            if cur < vwap:
                vwap_pos = "Below VWAP"
            row = []
            row.append(name)
            row.append(round(cur, 2))
            row.append(round(chg, 2))
            row.append(round(gap, 2))
            row.append(round(vwap, 2))
            row.append(vwap_pos)
            row.append(round(rsi, 1))
            row.append(round(macd_v, 2))
            row.append(round(atr, 2))
            row.append(orb_st)
            row.append(pdh_st)
            row.append(str(round(v_ratio, 1)) + "x")
            row.append(round(v_ratio, 2))
            row.append(round(ema9, 2))
            row.append(round(ema21, 2))
            row.append(round(p_high, 2))
            row.append(round(p_low, 2))
            row.append(round(orb_h, 2))
            row.append(round(orb_l, 2))
            row.append(round(piv, 2))
            row.append(round(r1, 2))
            row.append(round(s1, 2))
            row.append(round(r2, 2))
            row.append(round(s2, 2))
            data_list.append(row)
        except:
            continue

cols = ["Symbol", "Price", "Change %", "Gap %"]
cols = cols + ["VWAP", "VWAP Pos", "RSI", "MACD"]
cols = cols + ["ATR", "ORB", "PDH/PDL", "Vol"]
cols = cols + ["VolRatio", "EMA9", "EMA21"]
cols = cols + ["PDH", "PDL", "ORB_H", "ORB_L"]
cols = cols + ["Pivot", "R1", "S1", "R2", "S2"]
df_final = pd.DataFrame(data_list, columns=cols)

if not df_final.empty:
    signals = []
    reasons = []
    for _, r in df_final.iterrows():
        ch2 = r["Change %"]
        orb2 = r["ORB"]
        pdh2 = r["PDH/PDL"]
        vr2 = r["VolRatio"]
        rsi2 = r["RSI"]
        vwap2 = r["VWAP Pos"]
        sig_tmp = "Neutral"
        rea_tmp = "Inside Range"
        if "Above PDH" in pdh2 and "Breakout Up" in orb2 and vr2 >= 1.5:
            sig_tmp = "Strong Buy"
            rea_tmp = "PDH + ORB + Volume"
        if "Above PDH" in pdh2 and sig_tmp == "Neutral":
            sig_tmp = "Buy"
            rea_tmp = "Above PDH"
        if "Breakout Up" in orb2 and sig_tmp == "Neutral" and vr2 >= 1.5 and vwap2 == "Above VWAP":
            sig_tmp = "Buy"
            rea_tmp = "ORB + VWAP + Volume"
        if "Breakout Up" in orb2 and sig_tmp == "Neutral":
            sig_tmp = "Watch"
            rea_tmp = "ORB Breakout"
        if "Below PDL" in pdh2 and "Breakdown" in orb2 and sig_tmp == "Neutral":
            sig_tmp = "Strong Sell"
            rea_tmp = "PDL + ORB Breakdown"
        if "Below PDL" in pdh2 and sig_tmp == "Neutral":
            sig_tmp = "Sell"
            rea_tmp = "Below PDL"
        if "Breakdown" in orb2 and sig_tmp == "Neutral" and vwap2 == "Below VWAP":
            sig_tmp = "Sell"
            rea_tmp = "ORB + VWAP Breakdown"
        if "Breakdown" in orb2 and sig_tmp == "Neutral":
            sig_tmp = "Watch"
            rea_tmp = "ORB Breakdown"
        if rsi2 >= 72 and sig_tmp == "Neutral":
            sig_tmp = "Wait"
            rea_tmp = "Overbought"
        if rsi2 <= 28 and sig_tmp == "Neutral":
            sig_tmp = "Wait"
            rea_tmp = "Oversold"
        if ch2 >= 0.8 and vr2 >= 1.2 and sig_tmp == "Neutral":
            sig_tmp = "Watch"
            rea_tmp = "Momentum + Volume"
        if ch2 < -0.5 and sig_tmp == "Neutral":
            sig_tmp = "Avoid"
            rea_tmp = "Weak Structure"
        signals.append(sig_tmp)
        reasons.append(rea_tmp)
    df_final["Signal"] = signals
    df_final["Reason"] = reasons
    df_final = df_final.sort_values("Change %", ascending=False)

if not df_final.empty:
    b = len(df_final[df_final["Signal"].str.contains("Buy")])
    s = len(df_final[df_final["Signal"].str.contains("Sell")])
    ab = len(df_final[df_final["Change %"] > 0])
    dn = len(df_final[df_final["Change %"] < 0])
    st.markdown("#### Market Breadth")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Buy Signals", b)
    m2.metric("Sell Signals", s)
    m3.metric("Advancing", ab)
    m4.metric("Declining", dn)
    tg = df_final.iloc[0]
    tl = df_final.iloc[-1]
    st.success("Top Gainer: " + str(tg["Symbol"]))
    st.error("Top Loser: " + str(tl["Symbol"]))

st.markdown("### Intraday Scanner - Top 30")
f1, f2, f3 = st.columns(3)
with f1:
    search = st.text_input("Search Stock", key="search_box")
with f2:
    sig_filter = st.selectbox("Filter by Signal", ["All", "Strong Buy", "Buy", "Strong Sell", "Sell", "Watch", "Neutral", "Wait", "Avoid"])
with f3:
    sort_by = st.selectbox("Sort By", ["Change %", "Volume", "RSI", "Price"])
df_show = df_final.copy()
if search.strip() != "":
    df_show = df_show[df_show["Symbol"].str.contains(search.strip().upper(), case=False, regex=False, na=False)]
if sig_filter != "All":
    df_show = df_show[df_show["Signal"] == sig_filter]
if sort_by == "Volume":
    df_show = df_show.sort_values("VolRatio", ascending=False)
if sort_by == "RSI":
    df_show = df_show.sort_values("RSI", ascending=False)
if sort_by == "Price":
    df_show = df_show.sort_values("Price", ascending=False)
if sort_by == "Change %":
    df_show = df_show.sort_values("Change %", ascending=False)
show_cols = ["Symbol", "Price", "Change %", "Gap %"]
show_cols = show_cols + ["VWAP Pos", "RSI", "MACD"]
show_cols = show_cols + ["ORB", "PDH/PDL", "Vol"]
show_cols = show_cols + ["Signal", "Reason"]
st.dataframe(df_show[show_cols], use_container_width=True, hide_index=True, height=520)
if not df_show.empty:
    csv = df_show[show_cols].to_csv(index=False)
    st.download_button("Download Scanner CSV", csv, "scanner.csv", "text/csv")

st.markdown("### Watchlist")
wl_stock = st.selectbox("Add to Watchlist", [x[0] for x in stocks_list], key="wl_add")
cwl1, cwl2 = st.columns(2)
with cwl1:
    if st.button("Add to Watchlist"):
        if wl_stock not in st.session_state.watchlist:
            st.session_state.watchlist.append(wl_stock)
            st.success(wl_stock + " Added")
        if wl_stock in st.session_state.watchlist:
            st.info("In Watchlist")
with cwl2:
    if st.button("Clear Watchlist"):
        st.session_state.watchlist = []
        st.success("Watchlist Cleared")
if len(st.session_state.watchlist) > 0:
    wl_df = df_final[df_final["Symbol"].isin(st.session_state.watchlist)]
    st.dataframe(wl_df[show_cols], use_container_width=True, hide_index=True)
if len(st.session_state.watchlist) == 0:
    st.info("Watchlist empty.")

st.divider()
st.markdown("### Stock Detail & Trade Setup")
all_names = []
for x in stocks_list:
    all_names.append(x[0])
sel = st.selectbox("Select Stock", all_names, index=0)
sel_row = None
if not df_final.empty:
    tmp = df_final[df_final["Symbol"] == sel]
    if not tmp.empty:
        sel_row = tmp.iloc[0]

if sel_row is not None:
    cur = float(sel_row["Price"])
    vwap = float(sel_row["VWAP"])
    rsi = float(sel_row["RSI"])
    atr = float(sel_row["ATR"])
    ema9 = float(sel_row["EMA9"])
    ema21 = float(sel_row["EMA21"])
    orb_h = float(sel_row["ORB_H"])
    orb_l = float(sel_row["ORB_L"])
    p_high = float(sel_row["PDH"])
    p_low = float(sel_row["PDL"])
    piv = float(sel_row["Pivot"])
    r1 = float(sel_row["R1"])
    s1 = float(sel_row["S1"])
    r2 = float(sel_row["R2"])
    s2 = float(sel_row["S2"])
    chg = float(sel_row["Change %"])
    gap = float(sel_row["Gap %"])
    sig = str(sel_row["Signal"])
    st.markdown("#### " + sel + " | Rs " + str(cur))
    d1, d2, d3, d4, d5 = st.columns(5)
    d1.metric("VWAP", round(vwap, 2))
    d2.metric("RSI", round(rsi, 1))
    d3.metric("ATR", round(atr, 2))
    d4.metric("EMA 9 / 21", str(round(ema9, 1)) + " / " + str(round(ema21, 1)))
    d5.metric("Signal", sig)
    st.info("Change: " + str(chg) + "% | Gap: " + str(gap) + "%")
    st.info("PDH: " + str(p_high) + " | PDL: " + str(p_low))
    st.info("ORB Range: " + str(orb_l) + " - " + str(orb_h))
    st.info("Pivot: " + str(piv) + " | R1: " + str(r1) + " | S1: " + str(s1))
    st.info("R2: " + str(r2) + " | S2: " + str(s2))
    sl_buy = round(min(orb_l, s1) - atr * 0.2, 2)
    risk_buy = cur - sl_buy
    if risk_buy <= 0:
        risk_buy = atr * 1.5
        sl_buy = round(cur - risk_buy, 2)
    qty_buy = int(risk_money / (risk_buy + 0.000001))
    if risk_buy <= 0:
        qty_buy = 0
    t1_buy = round(cur + atr * 1.5, 2)
    if p_high > cur and p_high < t1_buy + atr:
        t1_buy = round(p_high, 2)
    t2_buy = round(t1_buy + atr * 1.5, 2)
    fib_buy = round(cur + risk_buy * 1.618, 2)
    if fib_buy > t2_buy:
        t2_buy = fib_buy
    t3_buy = round(t2_buy + (orb_h - orb_l), 2)
    rr1 = round((t1_buy - cur) / (risk_buy + 0.000001), 2)
    rr2 = round((t2_buy - cur) / (risk_buy + 0.000001), 2)
    rr3 = round((t3_buy - cur) / (risk_buy + 0.000001), 2)
    sl_sell = round(max(orb_h, r1) + atr * 0.2, 2)
    risk_sell = sl_sell - cur
    if risk_sell <= 0:
        risk_sell = atr * 1.5
        sl_sell = round(cur + risk_sell, 2)
    qty_sell = int(risk_money / (risk_sell + 0.000001))
    if risk_sell <= 0:
        qty_sell = 0
    t1_sell = round(cur - atr * 1.5, 2)
    if p_low < cur and p_low > t1_sell - atr:
        t1_sell = round(p_low, 2)
    t2_sell = round(t1_sell - atr * 1.5, 2)
    fib_sell = round(cur - risk_sell * 1.618, 2)
    if fib_sell < t2_sell:
        t2_sell = fib_sell
    t3_sell = round(t2_sell - (orb_h - orb_l), 2)
    rr1s = round((cur - t1_sell) / (risk_sell + 0.000001), 2)
    rr2s = round((cur - t2_sell) / (risk_sell + 0.000001), 2)
    rr3s = round((cur - t3_sell) / (risk_sell + 0.000001), 2)
    st.markdown("### Trade Setup")
    col_a, col_b = st.columns(2)
    with col_a:
        st.success("Long Setup")
        st.write("Entry: " + str(orb_h))
        st.write("Stop Loss: " + str(sl_buy))
        st.write("Quantity: " + str(qty_buy))
        st.write("Target 1: " + str(t1_buy) + " RR " + str(rr1))
        st.write("Target 2: " + str(t2_buy) + " RR " + str(rr2))
        st.write("Target 3: " + str(t3_buy) + " RR " + str(rr3))
    with col_b:
        st.error("Short Setup")
        st.write("Entry: " + str(orb_l))
        st.write("Stop Loss: " + str(sl_sell))
        st.write("Quantity: " + str(qty_sell))
        st.write("Target 1: " + str(t1_sell) + " RR " + str(rr1s))
        st.write("Target 2: " + str(t2_sell) + " RR " + str(rr2s))
        st.write("Target 3: " + str(t3_sell) + " RR " + str(rr3s))
    if "Buy" in sig and cur > vwap:
        st.success("Bias: Long - Above VWAP")
    if "Sell" in sig and cur < vwap:
        st.error("Bias: Short - Below VWAP")
    if rsi >= 70:
        st.warning("Bias: Avoid Long - RSI Overbought")
    if rsi <= 30:
        st.warning("Bias: Avoid Short - RSI Oversold")
    if "Buy" not in sig and "Sell" not in sig:
        st.info("Bias: Wait - Inside ORB Range")
    if "Buy" not in sig and "Sell" not in sig:
        st.info("Long above " + str(orb_h))
    if "Buy" not in sig and "Sell" not in sig:
        st.info("Short below " + str(orb_l))
        import streamlit as st
import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta
import pytz
import time
from streamlit_autorefresh import st_autorefresh
import streamlit.components.v1 as components

st.set_page_config(page_title="Intraday Scanner", layout="wide")
st.title("📈 Intraday Scanner - Top 30")

st.markdown("""
<style>
.stApp { background-color: #0E1117; color: white; }
div[data-testid="stMetricValue"] { font-size: 20px; }
</style>
""", unsafe_allow_html=True)

if "watchlist" not in st.session_state:
    st.session_state.watchlist = []
if "history" not in st.session_state:
    st.session_state.history = {}

st.sidebar.header("⚙️ Settings")
auto_refresh = st.sidebar.checkbox("Auto Refresh (60s)", value=True)
if auto_refresh:
    st_autorefresh(interval=60000, key="refresh")

ALL_SYMBOLS = ["RELIANCE","HDFCBANK","ICICIBANK","INFY","TCS","HDFC","SBIN","BHARTIARTL","ITC","KOTAKBANK","LT","AXISBANK","ASIANPAINT","MARUTI","TITAN","SUNPHARMA","TATAMOTORS","TATASTEEL","WIPRO","ONGC","NTPC","POWERGRID","ULTRACEMCO","NESTLEIND","JSWSTEEL","HINDALCO","ADANIENT","ADANIPORTS","COALINDIA","BPCL","BAJFINANCE","BAJAJFINSV","DRREDDY","EICHERMOTOR","GRASIM","HEROMOTOCO","HINDUNILVR","M&M","TECHM","UPL","DIVISLAB","CIPLA","BRITANNIA","TATACONSUM","APOLLOHOSP","BAJAJ-AUTO","INDUSINDBK","ZOMATO","PAYTM","NYKAA","DMART","BEL","HAL","IRCTC","RVNL","SUZLON","YESBANK","IDEA","PNB","BANKBARODA","CANBK","NHPC","SJVN","TATAPOWER","ADANIGREEN","ADANIENSOL","JIOFIN","LICI","SBILIFE","HDFCLIFE","ICICIPRULI","ICICIGI","POLYCAB","HAVELLS","PIDILITEPRODUCT","AMBUJACEM","ACC","SHREECEM","DLF","GODREJPROP","OBEROIRLTY","PRESTIGE","LODHA","VEDL","NMDC","SAIL","GAIL","PETRONET","IOC","HINDPETRO","MRPL","CHENNPETRO","TORNTPHARM","LUPIN","AUROPHARMA","BIOCON","ALKEM","TORNTPOWER","ADANIPOWER","JSWENERGY","TATAELXSI","PERSISTENT","COFORGE","MPHASIS","LTIM","HCLTECH","OFSS","KPITTECH","TATATECH","MASTEK","CYIENT","ZYDUSLIFE","GLENMARK","MANKIND","JBCHEPHARM","IPCALAB","LAURUSLABS","DEEPAKNTR","ATUL","AARTIIND","NAVINFLUOR","PIIND","UPL","COROMANDEL","CHAMBLFERT","GNFC","GSFC","FACT","RCF","NATIONALUM","HINDZINC","VEDL","JINDALSTEL","JSL","WELCORP","RATNAMANI","APLAPOLLO","JINDALSAW","VTL","TRIDENT","RAYMOND","VARDHMAN","ARVIND","PAGEIND","DOLLAR","LUXIND","KPRMILL","GOKEX","CENTURYPLY","GREENPLY","CERA","KAJARIACER","SOMANYCERA","HSIL","RAJESHEXPO","THANGAMAYIL","MUTHOOTFIN","MANAPPURAM","IIFL","CHOLAFIN","M&MFIN","SHRIRAMFIN","PFC","RECLTD","IRFC","HUDCO","NBCC","ENGINERSIN","BEML","BDL","MAZAGON","COCHINSHIP","GRSE","PSB","UCOBANK","CENTRALBK","MAHABANK","INDIANB","IOB","BANKINDIA"]

def get_sector(sym):
    if sym in ["RELIANCE","ONGC","BPCL","IOC","HINDPETRO","GAIL","PETRONET","ADANIGREEN","ADANIENSOL","TATAPOWER","NTPC","POWERGRID","NHPC","SJVN","ADANIPOWER","JSWENERGY","TORNTPOWER"]: return "Energy"
    if sym in ["HDFCBANK","ICICIBANK","SBIN","KOTAKBANK","AXISBANK","INDUSINDBK","PNB","BANKBARODA","CANBK","YESBANK","IDEA","BANKINDIA","IOB","UCOBANK","CENTRALBK","MAHABANK","INDIANB","PSB"]: return "Banking"
    if sym in ["INFY","TCS","WIPRO","TECHM","HCLTECH","LTIM","MPHASIS","COFORGE","PERSISTENT","TATAELXSI","KPITTECH","TATATECH","OFSS","MASTEK","CYIENT"]: return "IT"
    if sym in ["TATASTEEL","JSWSTEEL","HINDALCO","VEDL","NMDC","SAIL","JINDALSTEL","HINDZINC","NATIONALUM","JSL"]: return "Metal"
    if sym in ["MARUTI","TATAMOTORS","M&M","HEROMOTOCO","BAJAJ-AUTO","EICHERMOTOR"]: return "Auto"
    if sym in ["SUNPHARMA","DRREDDY","CIPLA","DIVISLAB","TORNTPHARM","LUPIN","AUROPHARMA","BIOCON","ALKEM","ZYDUSLIFE","GLENMARK","MANKIND","JBCHEPHARM","IPCALAB","LAURUSLABS"]: return "Pharma"
    if sym in ["BEL","HAL","BDL","MAZAGON","COCHINSHIP","GRSE","BEML"]: return "Defence"
    if sym in ["IRCTC","RVNL","TITAN","TATACONSUM","ITC","HINDUNILVR","NESTLEIND","BRITANNIA","DMART","NYKAA","ZOMATO","PAYTM","JIOFIN","LICI"]: return "Consumer"
    return "Other"

@st.cache_data(ttl=60)
def fetch_data(symbols):
    rows = []
    for sym in symbols:
        try:
            t = yf.Ticker(sym + ".NS")
            df = t.history(period="5d", interval="1d")
            df15 = t.history(period="2d", interval="15m")
            if df.empty: continue
            ltp = float(df["Close"].iloc[-1])
            prev = float(df["Close"].iloc[-2]) if len(df) > 1 else ltp
            chg = ((ltp - prev) / prev * 100) if prev else 0
            vol = int(df["Volume"].iloc[-1]) if "Volume" in df else 0
            avg_vol = int(df["Volume"].mean()) if "Volume" in df else 1
            rvol = round(vol / avg_vol, 2) if avg_vol else 0
            high = float(df["High"].iloc[-1]); low = float(df["Low"].iloc[-1])
            vwap = round(float((df["Close"] * df["Volume"]).sum() / df["Volume"].sum()), 2) if df["Volume"].sum() else ltp
            mom = 0
            if not df15.empty and len(df15) > 2:
                mom = round((float(df15["Close"].iloc[-1]) - float(df15["Close"].iloc[-2])) / float(df15["Close"].iloc[-2]) * 100, 2)
            score = 0
            if chg > 0: score += 20
            if rvol > 1.5: score += 25
            if ltp > vwap: score += 20
            if mom > 0: score += 15
            if chg > 1: score += 20
            signal = "🟢 STRONG BUY" if score >= 80 else "🟡 BUY" if score >= 60 else "🔴 AVOID" if score < 30 else "⚪ NEUTRAL"
            rows.append({"Symbol": sym, "Sector": get_sector(sym), "LTP": round(ltp, 2), "Change %": round(chg, 2), "Volume": vol, "RVOL": rvol, "VWAP": vwap, "Momentum %": mom, "Score": score, "Signal": signal, "High": round(high, 2), "Low": round(low, 2)})
        except: continue
    return pd.DataFrame(rows)

with st.spinner("Scanning..."):
    df = fetch_data(ALL_SYMBOLS)

if df.empty:
    st.warning("No data. Try again.")
    st.stop()

df_sorted = df.sort_values("Score", ascending=False)
df_final = df_sorted.head(30).copy()

st.subheader("🏆 Intraday Scanner - Top 30")

f1, f2, f3 = st.columns(3)
with f1:
    search = st.text_input("Search Stock", key="search_box")
with f2:
    sector_filter = st.selectbox("Filter by Sector", ["All"] + sorted(df_final["Sector"].unique().tolist()))
with f3:
    signal_filter = st.selectbox("Filter by Signal", ["All", "🟢 STRONG BUY", "🟡 BUY", "⚪ NEUTRAL", "🔴 AVOID"])

df_show = df_final.copy()
if search.strip() != "":
    df_show = df_show[df_show["Symbol"].str.contains(search.strip().upper(), case=False, regex=False, na=False)]
if sector_filter != "All":
    df_show = df_show[df_show["Sector"] == sector_filter]
if signal_filter != "All":
    df_show = df_show[df_show["Signal"] == signal_filter]

show_cols = ["Symbol","Sector","LTP","Change %","Volume","RVOL","VWAP","Momentum %","Score","Signal"]
st.dataframe(df_show[show_cols], use_container_width=True, hide_index=True)

st.markdown("---")
st.subheader("⭐ Watchlist")
if not df_show.empty:
    sel = st.selectbox("Select Stock for Watchlist", df_show["Symbol"].tolist())
    if st.button("➕ Add to Watchlist"):
        if sel not in st.session_state.watchlist:
            st.session_state.watchlist.append(sel)
            st.success(f"{sel} added!")
    if st.session_state.watchlist:
        st.write(", ".join(st.session_state.watchlist))
        if st.button("Clear Watchlist"):
            st.session_state.watchlist = []
            st.rerun()

st.markdown("---")
st.caption("Educational Only. Trading involves risk.")
