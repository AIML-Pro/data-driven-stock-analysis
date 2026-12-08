"""
========================================================================
STREAMLIT DASHBOARD  -  Data-Driven Stock Analysis (Nifty 50)
========================================================================

HOW TO RUN THIS APP
-------------------
Open a terminal in the project folder and type:

    streamlit run app.py

A web page opens in your browser with an interactive dashboard.

WHAT IT SHOWS
-------------
  - Market summary cards (green vs red stocks, average price, volume)
  - Top 10 best and worst stocks
  - Volatility of stocks
  - Cumulative return of top performers
  - Sector-wise average return
  - Correlation heatmap
  - Monthly top 5 gainers & losers

The app reads the CSV files that Steps 1-3 created in the output/ folder,
so make sure you run the three scripts first (see the README).
"""

import os
import pandas as pd
import plotly.express as px      # plotly = interactive charts you can hover over
import streamlit as st          # streamlit = turns a Python script into a web app


# ----------------------------------------------------------------------
# PAGE SETTINGS  (title and layout)
# ----------------------------------------------------------------------
st.set_page_config(page_title="Nifty 50 Stock Analysis", layout="wide")

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
OUTPUT       = os.path.join(PROJECT_ROOT, "output")


# ----------------------------------------------------------------------
# LOAD DATA  (cached so the app stays fast)
# ----------------------------------------------------------------------
# @st.cache_data means "remember the result so we don't re-read files on
# every click". This makes the dashboard snappy.
@st.cache_data
def load_everything():
    prices  = pd.read_csv(os.path.join(OUTPUT, "all_stocks.csv"), parse_dates=["date"])
    summary = pd.read_csv(os.path.join(OUTPUT, "stock_summary.csv"))
    sector  = pd.read_csv(os.path.join(OUTPUT, "sector_summary.csv"))
    market  = pd.read_csv(os.path.join(OUTPUT, "market_summary.csv")).iloc[0]
    monthly = pd.read_csv(os.path.join(OUTPUT, "monthly_returns.csv"))

    # Add daily returns (used for cumulative return chart).
    prices = prices.sort_values(["Ticker", "date"])
    prices["daily_return"] = prices.groupby("Ticker")["close"].pct_change()
    return prices, summary, sector, market, monthly


prices, summary, sector, market, monthly = load_everything()


# ----------------------------------------------------------------------
# TITLE
# ----------------------------------------------------------------------
st.title("📈 Data-Driven Stock Analysis — Nifty 50")
st.caption("Organising, cleaning and visualising one year of Nifty 50 market data.")


# ----------------------------------------------------------------------
# SECTION 1 : MARKET SUMMARY CARDS
# ----------------------------------------------------------------------
st.header("Market Summary")

# st.columns puts items side by side.
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total Stocks",  int(market["total_stocks"]))
c2.metric("🟢 Green Stocks", int(market["green_stocks"]))
c3.metric("🔴 Red Stocks",   int(market["red_stocks"]))
c4.metric("Avg Price (₹)",  f'{market["avg_price"]:.0f}')
c5.metric("Avg Volume",     f'{int(market["avg_volume"]):,}')

st.info(
    f'Best performer: **{market["best_stock"]}** ({market["best_return"]:.1f}%)  |  '
    f'Worst performer: **{market["worst_stock"]}** ({market["worst_return"]:.1f}%)'
)


# ----------------------------------------------------------------------
# SECTION 2 : TOP 10 GREEN AND RED STOCKS
# ----------------------------------------------------------------------
st.header("Top 10 Best & Worst Stocks (Yearly Return)")

col_left, col_right = st.columns(2)

top10_green = summary.sort_values("yearly_return_pct", ascending=False).head(10)
top10_red   = summary.sort_values("yearly_return_pct").head(10)

with col_left:
    st.subheader("🟢 Top 10 Gainers")
    fig = px.bar(top10_green, x="yearly_return_pct", y="Ticker",
                 orientation="h", color_discrete_sequence=["#2e7d32"],
                 labels={"yearly_return_pct": "Yearly Return (%)"})
    fig.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig, use_container_width=True)

with col_right:
    st.subheader("🔴 Top 10 Losers")
    fig = px.bar(top10_red, x="yearly_return_pct", y="Ticker",
                 orientation="h", color_discrete_sequence=["#c62828"],
                 labels={"yearly_return_pct": "Yearly Return (%)"})
    fig.update_layout(yaxis={"categoryorder": "total descending"})
    st.plotly_chart(fig, use_container_width=True)


# ----------------------------------------------------------------------
# SECTION 3 : VOLATILITY
# ----------------------------------------------------------------------
st.header("Volatility — Top 10 Most Volatile Stocks")
top_vol = summary.sort_values("volatility", ascending=False).head(10)
fig = px.bar(top_vol, x="Ticker", y="volatility",
             color_discrete_sequence=["#1565c0"],
             labels={"volatility": "Volatility (Std Dev of Daily Returns)"})
st.plotly_chart(fig, use_container_width=True)


# ----------------------------------------------------------------------
# SECTION 4 : CUMULATIVE RETURN (interactive — user picks the stocks)
# ----------------------------------------------------------------------
st.header("Cumulative Return Over Time")

default_top5 = summary.sort_values("yearly_return_pct", ascending=False).head(5)["Ticker"].tolist()
chosen = st.multiselect("Choose stocks to compare:",
                        options=sorted(summary["Ticker"]),
                        default=default_top5)

if chosen:
    frames = []
    for t in chosen:
        g = prices[prices["Ticker"] == t].sort_values("date").copy()
        g["cumulative_return_pct"] = ((1 + g["daily_return"].fillna(0)).cumprod() - 1) * 100
        frames.append(g[["date", "Ticker", "cumulative_return_pct"]])
    plot_df = pd.concat(frames)
    fig = px.line(plot_df, x="date", y="cumulative_return_pct", color="Ticker",
                  labels={"cumulative_return_pct": "Cumulative Return (%)"})
    st.plotly_chart(fig, use_container_width=True)
else:
    st.warning("Please select at least one stock.")


# ----------------------------------------------------------------------
# SECTION 5 : SECTOR PERFORMANCE
# ----------------------------------------------------------------------
st.header("Average Yearly Return by Sector")
sector_sorted = sector.sort_values("yearly_return_pct", ascending=False)
fig = px.bar(sector_sorted, x="Sector", y="yearly_return_pct",
             color="yearly_return_pct", color_continuous_scale="RdYlGn",
             labels={"yearly_return_pct": "Avg Yearly Return (%)"})
st.plotly_chart(fig, use_container_width=True)


# ----------------------------------------------------------------------
# SECTION 6 : CORRELATION HEATMAP
# ----------------------------------------------------------------------
st.header("Stock Price Correlation Heatmap")
st.caption("Red = move together, Blue = move oppositely.")
price_table = prices.pivot_table(index="date", columns="Ticker", values="close")
corr = price_table.corr()
fig = px.imshow(corr, color_continuous_scale="RdBu_r", aspect="auto")
fig.update_layout(height=700)
st.plotly_chart(fig, use_container_width=True)


# ----------------------------------------------------------------------
# SECTION 7 : MONTHLY TOP 5 GAINERS & LOSERS
# ----------------------------------------------------------------------
st.header("Top 5 Gainers & Losers by Month")
month_choice = st.selectbox("Pick a month:", sorted(monthly["month"].unique()))
data = monthly[monthly["month"] == month_choice].sort_values("monthly_return_pct")
losers  = data.head(5)
gainers = data.tail(5)
combined = pd.concat([losers, gainers])
fig = px.bar(combined, x="monthly_return_pct", y="Ticker", orientation="h",
             color="monthly_return_pct", color_continuous_scale="RdYlGn",
             labels={"monthly_return_pct": "Monthly Return (%)"})
fig.update_layout(yaxis={"categoryorder": "total ascending"})
st.plotly_chart(fig, use_container_width=True)


# ----------------------------------------------------------------------
# RAW DATA (optional expandable table)
# ----------------------------------------------------------------------
with st.expander("See the full per-stock summary table"):
    st.dataframe(summary.sort_values("yearly_return_pct", ascending=False),
                 use_container_width=True)
