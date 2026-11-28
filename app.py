import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, time
from zoneinfo import ZoneInfo

# ============================================================
# NSE SCANNER PRO v2
# Educational market-monitoring dashboard.
# Data source: Yahoo Finance via yfinance (not an exchange feed).
# ============================================================

st.set_page_config(
    page_title="NSE Scanner Pro v2",
    page_icon="📈",
    layout="wide",
)

TZ = ZoneInfo("Asia/Kolkata")
IST = "Asia/Kolkata"

# 20 liquid, widely followed NSE symbols. Edit this list if required.
STOCKS = [
    "RELIANCE.NS", "HDFCBANK.NS", "ICICIBANK.NS", "SBIN.NS",
    "INFY.NS", "TCS.NS", "LT.NS", "ITC.NS", "AXISBANK.NS",
    "KOTAKBANK.NS", "BHARTIARTL.NS", "MARUTI.NS", "TMPV.NS",
    "SUNPHARMA.NS", "TITAN.NS", "BEL.NS", "POWERGRID.NS",
    "NTPC.NS", "ONGC.NS", "TATASTEEL.NS",
]

# Yahoo intraday data availability is limited and may be delayed,
# throttled, incomplete, or unavailable. This is NOT exchange-grade data.
DATA_CACHE_SECONDS = 180
UI_REFRESH_SECONDS = 60


def now_ist():
    return datetime.now(TZ)


def clean_yahoo_frame(raw, symbol):
    """Extract one ticker from yfinance's possible column layouts."""
    if raw is None or raw.empty:
        return pd.DataFrame()

    frame = raw.copy()

    if isinstance(frame.columns, pd.MultiIndex):
        extracted = None
        for level in range(frame.columns.nlevels):
            values = frame.columns.get_level_values(level)
            if symbol in values:
                extracted = frame.xs(symbol, axis=1, level=level, drop_level=True)
                break
        if extracted is None:
            return pd.DataFrame()
        frame = extracted

    required = ["Open", "High", "Low", "Close", "Volume"]
    if not all(col in frame.columns for col in required):
        return pd.DataFrame()

    frame = frame[required].copy()
    for col in required:
        frame[col] = pd.to_numeric(frame[col], errors="coerce")

    frame = frame.dropna(subset=["Open", "High", "Low", "Close"])
    frame = frame[~frame.index.duplicated(keep="last")].sort_index()

    if not isinstance(frame.index, pd.DatetimeIndex):
        return pd.DataFrame()

    if frame.index.tz is None:
        frame.index = frame.index.tz_localize("UTC").tz_convert(IST)
    else:
        frame.index = frame.index.tz_convert(IST)

    # Keep regular NSE cash-market session only.
    frame = frame.between_time("09:15", "15:30")
    return frame


@st.cache_data(ttl=DATA_CACHE_SECONDS, max_entries=2, show_spinner=False)
def download_market_data(symbols):
    """
    One bulk Yahoo request for 5-minute candles.
    15-minute candles are resampled locally from these 5-minute bars.
    Cache TTL is intentionally longer than UI refresh to reduce 429 risk.
    """
    fetched_at = now_ist().isoformat()
    try:
        raw = yf.download(
            tickers=list(symbols),
            period="5d",
            interval="5m",
            group_by="ticker",
            auto_adjust=False,
            prepost=False,
            threads=False,
            progress=False,
            timeout=20,
            multi_level_index=True,
        )
    except Exception as exc:
        return {}, fetched_at, f"Yahoo Finance request failed: {type(exc).__name__}: {exc}"

    if raw is None or raw.empty:
        return {}, fetched_at, "Yahoo Finance returned no candles. It may be rate-limited or the market may be closed."

    result = {}
    for symbol in symbols:
        try:
            one = clean_yahoo_frame(raw, symbol)
            if not one.empty:
                result[symbol] = one
        except Exception:
            continue

    if not result:
        return {}, fetched_at, "No usable ticker data was returned. Check Yahoo availability and symbol mapping."

    return result, fetched_at, ""


def add_indicators(frame):
    """Return a copy with EMA, Wilder RSI, ATR, and session VWAP."""
    df = frame.copy()
    close = df["Close"]
    high = df["High"]
    low = df["Low"]
    volume = df["Volume"].fillna(0).clip(lower=0)

    df["EMA9"] = close.ewm(span=9, adjust=False, min_periods=9).mean()
    df["EMA20"] = close.ewm(span=20, adjust=False, min_periods=20).mean()

    delta = close.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()
    avg_loss = loss.ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()

    rs = avg_gain / avg_loss.replace(0, np.nan)
    rsi = 100 - (100 / (1 + rs))
    rsi = rsi.where(avg_loss != 0, 100)
    rsi = rsi.where(~((avg_gain == 0) & (avg_loss == 0)), 50)
    df["RSI14"] = rsi

    prev_close = close.shift(1)
    true_range = pd.concat(
        [
            high - low,
            (high - prev_close).abs(),
            (low - prev_close).abs(),
        ],
        axis=1,
    ).max(axis=1)
    df["ATR14"] = true_range.ewm(
        alpha=1 / 14, adjust=False, min_periods=14
    ).mean()

    # Session VWAP resets at the start of every trading date.
    typical_price = (high + low + close) / 3
    session_key = pd.Series(df.index.date, index=df.index)
    pv = typical_price * volume
    cum_pv = pv.groupby(session_key).cumsum()
    cum_vol = volume.groupby(session_key).cumsum().replace(0, np.nan)
    df["VWAP"] = cum_pv / cum_vol

    return df


def resample_15m(frame, current_time):
    """Resample 5-minute candles into 15-minute NSE-session-aligned candles."""
    if frame.empty:
        return pd.DataFrame()

    rule = frame.resample(
        "15min",
        origin="start_day",
        offset="9h15min",
        label="left",
        closed="left",
    )
    agg = rule.agg(
        {
            "Open": "first",
            "High": "max",
            "Low": "min",
            "Close": "last",
            "Volume": "sum",
        }
    ).dropna(subset=["Open", "High", "Low", "Close"])

    # Require all three 5-minute candles for a complete 15-minute candle.
    counts = frame["Close"].resample(
        "15min",
        origin="start_day",
        offset="9h15min",
        label="left",
        closed="left",
    ).count()
    agg = agg[counts.reindex(agg.index).fillna(0) >= 3]

    # Exclude the still-forming 15-minute candle.
    if agg.index.tz is not None:
        now = pd.Timestamp(current_time).tz_convert(agg.index.tz)
    else:
        now = pd.Timestamp(current_time)
    agg = agg[agg.index + pd.Timedelta(minutes=15) <= now]
    return agg


def previous_day_levels(frame, latest_date):
    daily = frame.groupby(pd.Index(frame.index.date)).agg(
        PDH=("High", "max"),
        PDL=("Low", "min"),
    )
    dates = list(daily.index)
    previous_dates = [d for d in dates if d < latest_date]
    if not previous_dates:
        return np.nan, np.nan
    prev = daily.loc[previous_dates[-1]]
    return float(prev["PDH"]), float(prev["PDL"])


def opening_range(frame, session_date):
    """Opening range = first 15 minutes, 09:15 through 09:30."""
    day = frame[frame.index.date == session_date]
    opening = day.between_time("09:15", "09:29")
    if len(opening) < 2:
        return np.nan, np.nan
    return float(opening["High"].max()), float(opening["Low"].min())


def analyze_symbol(symbol, raw_frame, current_time):
    frame = raw_frame.copy()

    # Ignore the currently forming 5-minute candle.
    now_ts = pd.Timestamp(current_time)
    if frame.index.tz is not None:
        now_ts = now_ts.tz_convert(frame.index.tz)
    frame = frame[frame.index + pd.Timedelta(minutes=5) <= now_ts]

    if len(frame) < 30:
        return None

    frame5 = add_indicators(frame)
    frame15_raw = resample_15m(frame, current_time)
    if len(frame15_raw) < 20:
        return None
    frame15 = add_indicators(frame15_raw)

    last5 = frame5.iloc[-1]
    last15 = frame15.iloc[-1]
    latest_date = frame.index[-1].date()

    # Today's change is measured from the first available regular-session open.
    today = frame[frame.index.date == latest_date]
    if today.empty:
        return None
    ltp = float(last5["Close"])
    day_open = float(today["Open"].iloc[0])
    change_pct = ((ltp - day_open) / day_open * 100) if day_open else np.nan

    orb_high, orb_low = opening_range(frame, latest_date)
    pdh, pdl = previous_day_levels(frame, latest_date)

    bullish_5m = (
        pd.notna(last5["VWAP"])
        and pd.notna(last5["EMA9"])
        and pd.notna(last5["EMA20"])
        and pd.notna(last5["RSI14"])
        and ltp > last5["VWAP"]
        and last5["EMA9"] > last5["EMA20"]
        and last5["RSI14"] > 50
    )
    bearish_5m = (
        pd.notna(last5["VWAP"])
        and pd.notna(last5["EMA9"])
        and pd.notna(last5["EMA20"])
        and pd.notna(last5["RSI14"])
        and ltp < last5["VWAP"]
        and last5["EMA9"] < last5["EMA20"]
        and last5["RSI14"] < 50
    )

    bullish_15m = (
        last15["Close"] > last15["EMA9"]
        and last15["EMA9"] > last15["EMA20"]
        and last15["RSI14"] > 50
    )
    bearish_15m = (
        last15["Close"] < last15["EMA9"]
        and last15["EMA9"] < last15["EMA20"]
        and last15["RSI14"] < 50
    )

    orb_up = pd.notna(orb_high) and ltp > orb_high
    orb_down = pd.notna(orb_low) and ltp < orb_low

    if bullish_5m and bullish_15m:
        setup = "Bullish watch"
        reason = "5m trend and 15m trend are aligned above VWAP/EMA."
    elif bearish_5m and bearish_15m:
        setup = "Bearish watch"
        reason = "5m trend and 15m trend are aligned below VWAP/EMA."
    elif orb_up and bullish_15m:
        setup = "Bullish ORB watch"
        reason = "Price is above the first-15-minute range and 15m trend confirms."
    elif orb_down and bearish_15m:
        setup = "Bearish ORB watch"
        reason = "Price is below the first-15-minute range and 15m trend confirms."
    else:
        setup = "No confirmed setup"
        reason = "5m and 15m conditions are not aligned."

    return {
        "Stock": symbol.replace(".NS", ""),
        "Price": round(ltp, 2),
        "From open %": round(change_pct, 2),
        "Setup": setup,
        "5m RSI": round(float(last5["RSI14"]), 1),
        "15m RSI": round(float(last15["RSI14"]), 1),
        "5m VWAP": round(float(last5["VWAP"]), 2) if pd.notna(last5["VWAP"]) else np.nan,
        "5m EMA9": round(float(last5["EMA9"]), 2),
        "5m EMA20": round(float(last5["EMA20"]), 2),
        "15m EMA9": round(float(last15["EMA9"]), 2),
        "15m EMA20": round(float(last15["EMA20"]), 2),
        "ORB High": round(orb_high, 2) if pd.notna(orb_high) else np.nan,
        "ORB Low": round(orb_low, 2) if pd.notna(orb_low) else np.nan,
        "PDH": round(pdh, 2) if pd.notna(pdh) else np.nan,
        "PDL": round(pdl, 2) if pd.notna(pdl) else np.nan,
        "ATR 5m": round(float(last5["ATR14"]), 2) if pd.notna(last5["ATR14"]) else np.nan,
        "Reason": reason,
        "Last candle": frame.index[-1].strftime("%d-%b %H:%M"),
        "_chart5": frame5.tail(100),
        "_chart15": frame15.tail(60),
    }


def market_status(current_time):
    weekday = current_time.weekday() < 5
    market_open = time(9, 15) <= current_time.time() <= time(15, 30)
    if weekday and market_open:
        return "Regular NSE session (clock-based; exchange holidays are not checked)"
    return "Outside regular NSE session (latest available candles may be old)"


st.title("📈 NSE Scanner Pro v2")
st.caption("Educational technical-market monitor • 5-minute + 15-minute confirmation")

with st.sidebar:
    st.subheader("Scanner settings")
    st.write("**Stocks:** 20")
    st.write("**Timeframes:** 5m + 15m")
    st.write("**Dashboard refresh:** 1 minute")
    st.write(f"**Data cache:** {DATA_CACHE_SECONDS // 60} minutes")
    st.info(
        "The screen refreshes every minute, but market data is cached for "
        f"{DATA_CACHE_SECONDS // 60} minutes to reduce repeated Yahoo requests."
    )
    if st.button("🔄 Force data refresh", width="stretch"):
        download_market_data.clear()
        st.rerun()
    st.caption("Data source: Yahoo Finance via yfinance. Not an official NSE feed.")

@st.fragment(run_every=f"{UI_REFRESH_SECONDS}s")
def live_dashboard():
    current_time = now_ist()
    st.caption(
        f"IST: {current_time.strftime('%d-%b-%Y %H:%M:%S')} • {market_status(current_time)}"
    )

    with st.spinner("Loading cached market candles..."):
        data_by_symbol, fetched_at, error = download_market_data(tuple(STOCKS))

    if error and not data_by_symbol:
        st.error(error)
        st.warning(
            "No signal is shown when data is unavailable. Wait and retry later; "
            "do not treat missing data as a market signal."
        )
        return

    rows = []
    chart_data = {}
    for symbol, frame in data_by_symbol.items():
        try:
            result = analyze_symbol(symbol, frame, current_time)
            if result:
                chart_data[result["Stock"]] = (
                    result.pop("_chart5"),
                    result.pop("_chart15"),
                )
                rows.append(result)
        except Exception:
            continue

    if not rows:
        st.warning(
            "Data arrived, but there are not enough complete 5m/15m candles "
            "to calculate the scanner yet."
        )
        return

    df = pd.DataFrame(rows).sort_values("From open %", ascending=False)
    fetch_time = pd.Timestamp(fetched_at).tz_convert(IST)
    st.caption(
        f"Last successful fetch: {fetch_time.strftime('%d-%b-%Y %H:%M:%S %Z')} "
        f"• Showing {len(df)} of {len(STOCKS)} symbols"
    )

    if error:
        st.warning(error)

    a, b, c = st.columns(3)
    bullish_count = df["Setup"].str.contains("Bullish", na=False).sum()
    bearish_count = df["Setup"].str.contains("Bearish", na=False).sum()
    a.metric("Bullish watch", int(bullish_count))
    b.metric("Bearish watch", int(bearish_count))
    c.metric("No confirmed setup", int((df["Setup"] == "No confirmed setup").sum()))

    st.subheader("Market scanner — all 20 stocks")
    display_cols = [
        "Stock", "Price", "From open %", "Setup",
        "5m RSI", "15m RSI", "5m VWAP", "ORB High", "ORB Low",
        "PDH", "PDL", "Last candle",
    ]
    st.dataframe(
        df[display_cols],
        width="stretch",
        hide_index=True,
        height=520,
    )

    st.subheader("Stock detail")
    selected = st.selectbox("Choose a stock", df["Stock"].tolist(), key="detail_stock")
    selected_row = df[df["Stock"] == selected].iloc[0]

    if "Bullish" in selected_row["Setup"]:
        st.success(f"**{selected_row['Setup']} — {selected}**")
    elif "Bearish" in selected_row["Setup"]:
        st.error(f"**{selected_row['Setup']} — {selected}**")
    else:
        st.info(f"**{selected_row['Setup']} — {selected}**")

    st.write(selected_row["Reason"])
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Latest completed close", f"₹{selected_row['Price']:.2f}")
    m2.metric("From open", f"{selected_row['From open %']:.2f}%")
    m3.metric("5m RSI", f"{selected_row['5m RSI']:.1f}")
    m4.metric("15m RSI", f"{selected_row['15m RSI']:.1f}")

    levels1, levels2 = st.columns(2)
    with levels1:
        st.write("**Intraday reference levels**")
        st.write(f"VWAP: ₹{selected_row['5m VWAP']}")
        st.write(f"ORB High: ₹{selected_row['ORB High']}")
        st.write(f"ORB Low: ₹{selected_row['ORB Low']}")
    with levels2:
        st.write("**Previous session levels**")
        st.write(f"PDH: ₹{selected_row['PDH']}")
        st.write(f"PDL: ₹{selected_row['PDL']}")
        st.write(f"5m ATR: ₹{selected_row['ATR 5m']}")

    if selected in chart_data:
        chart5, chart15 = chart_data[selected]
        st.write("**5-minute close and moving averages**")
        st.line_chart(chart5[["Close", "EMA9", "EMA20", "VWAP"]].dropna())
        st.write("**15-minute close and moving averages**")
        st.line_chart(chart15[["Close", "EMA9", "EMA20"]].dropna())

    st.caption(
        "Educational use only. Yahoo Finance data may be delayed, incomplete, "
        "rate-limited, or adjusted. Bullish/bearish labels are rule-based observations, "
        "not buy/sell instructions or a guarantee of future price movement. "
        "No order execution is provided."
    )

live_dashboard()
    
