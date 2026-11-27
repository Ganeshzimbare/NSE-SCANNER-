
import streamlit as st

# Page Settings
st.set_page_config(
    page_title="NSE Scanner",
    page_icon="📊",
    layout="wide"
)

# Dashboard Title
st.title("📊 NSE Market Intelligence Dashboard")
st.subheader("Educational Stock Market Scanner")

st.warning(
    "Demo Mode: This dashboard uses sample data, "
    "not live NSE market prices."
)

# Sample Stock Data
stocks = [
    {"Symbol": "DEMO1", "Price": 250, "Change": 2.5},
    {"Symbol": "DEMO2", "Price": 420, "Change": -1.2},
    {"Symbol": "DEMO3", "Price": 180, "Change": 3.8},
    {"Symbol": "DEMO4", "Price": 350, "Change": 0.8},
    {"Symbol": "DEMO5", "Price": 500, "Change": -2.1},
]

# Market Overview
col1, col2, col3 = st.columns(3)

col1.metric("Demo Stocks", len(stocks))
col2.metric("Positive Stocks", 3)
col3.metric("Scanner Status", "Active")

st.divider()

# Stock Scanner
st.header("🔍 Stock Scanner")

minimum_change = st.slider(
    "Minimum Price Change (%)",
    min_value=-5.0,
    max_value=5.0,
    value=0.0,
    step=0.5
)

filtered_stocks = [
    stock for stock in stocks
    if stock["Change"] >= minimum_change
]

st.write("### Scanner Results")

if filtered_stocks:
    st.dataframe(
        filtered_stocks,
        use_container_width=True
    )
else:
    st.info("No stocks found.")

# Demo Market Chart
st.header("📈 Demo Market Chart")

chart_data = {
    "Demo Index": [100, 105, 103, 110, 115, 112, 120]
}

st.line_chart(chart_data)

st.divider()

st.caption(
    "NSE Scanner | Educational Project | "
    "Sample data only. Not investment advice."
)

