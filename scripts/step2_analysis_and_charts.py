"""
========================================================================
STEP 2 : DATA ANALYSIS & VISUALISATION
========================================================================

WHAT THIS SCRIPT DOES
---------------------
It reads the combined CSV made in Step 1 and produces every analysis and
chart the project asks for:

  (A) Key metric tables
        - Top 10 Green (best) stocks by yearly return
        - Top 10 Red  (worst) stocks by yearly return
        - Market summary (green vs red count, average price, average volume)
  (1) Volatility analysis            -> bar chart of top 10 volatile stocks
  (2) Cumulative return over time    -> line chart of top 5 performers
  (3) Sector-wise performance        -> bar chart of avg return per sector
  (4) Stock price correlation        -> heatmap
  (5) Top 5 gainers & losers by month-> 12 small bar charts in one figure

All charts are saved as PNG images in  output/charts/  so they can be put
into the project report, the README, and the Power BI / Streamlit dashboards.
We also save a few summary CSV files that Power BI will read.

KEY FORMULAS USED (good to know for the viva)
---------------------------------------------
  Daily return   = (today_close - yesterday_close) / yesterday_close
  Yearly return  = (last_close - first_close) / first_close
  Volatility     = standard deviation of the daily returns
  Cumulative ret = running compounded total of daily returns
"""

import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")           # "Agg" = save charts to files, do not pop up a window
import matplotlib.pyplot as plt
import seaborn as sns           # seaborn makes nicer charts (used for the heatmap)


# ----------------------------------------------------------------------
# PATHS
# ----------------------------------------------------------------------
PROJECT_ROOT  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMBINED_CSV  = os.path.join(PROJECT_ROOT, "output", "all_stocks.csv")
SECTOR_CSV    = os.path.join(PROJECT_ROOT, "sector_data.csv")
CHARTS_FOLDER = os.path.join(PROJECT_ROOT, "output", "charts")
OUTPUT_FOLDER = os.path.join(PROJECT_ROOT, "output")
os.makedirs(CHARTS_FOLDER, exist_ok=True)

# A consistent look for every chart.
plt.rcParams["figure.autolayout"] = True
GREEN = "#2e7d32"
RED   = "#c62828"
BLUE  = "#1565c0"


# ----------------------------------------------------------------------
# LOAD AND PREPARE THE DATA
# ----------------------------------------------------------------------
def load_data():
    """Read the combined CSV and add a 'daily_return' column for every stock."""
    df = pd.read_csv(COMBINED_CSV, parse_dates=["date"])
    df = df.sort_values(["Ticker", "date"])

    # Daily return = percentage change of the close price from the previous day.
    # groupby("Ticker") makes sure we never mix two different companies together.
    df["daily_return"] = df.groupby("Ticker")["close"].pct_change()

    return df


# ----------------------------------------------------------------------
# (A) KEY METRICS : yearly return, green/red, market summary
# ----------------------------------------------------------------------
def yearly_return_table(df):
    """
    For each stock, yearly return = (last close - first close) / first close.
    Returned as a tidy table sorted from best to worst.
    """
    rows = []
    for ticker, g in df.groupby("Ticker"):
        g = g.sort_values("date")
        first_close = g["close"].iloc[0]
        last_close  = g["close"].iloc[-1]
        yearly_ret  = (last_close - first_close) / first_close
        rows.append({
            "Ticker": ticker,
            "first_close": round(first_close, 2),
            "last_close": round(last_close, 2),
            "yearly_return_pct": round(yearly_ret * 100, 2),
            "avg_close": round(g["close"].mean(), 2),
            "avg_volume": int(g["volume"].mean()),
            "volatility": round(g["daily_return"].std(), 4),
        })

    table = pd.DataFrame(rows).sort_values("yearly_return_pct", ascending=False)
    return table.reset_index(drop=True)


def market_summary(table):
    """Overall market numbers that go on the dashboard's top cards."""
    green_count = (table["yearly_return_pct"] > 0).sum()
    red_count   = (table["yearly_return_pct"] <= 0).sum()
    summary = {
        "total_stocks":   len(table),
        "green_stocks":   int(green_count),
        "red_stocks":     int(red_count),
        "avg_price":      round(table["avg_close"].mean(), 2),
        "avg_volume":     int(table["avg_volume"].mean()),
        "best_stock":     table.iloc[0]["Ticker"],
        "best_return":    table.iloc[0]["yearly_return_pct"],
        "worst_stock":    table.iloc[-1]["Ticker"],
        "worst_return":   table.iloc[-1]["yearly_return_pct"],
    }
    return summary


# ----------------------------------------------------------------------
# (1) VOLATILITY  -> bar chart of top 10 most volatile stocks
# ----------------------------------------------------------------------
def chart_volatility(table):
    top10 = table.sort_values("volatility", ascending=False).head(10)

    plt.figure(figsize=(10, 6))
    plt.bar(top10["Ticker"], top10["volatility"], color=BLUE)
    plt.title("Top 10 Most Volatile Stocks (Std. Dev. of Daily Returns)")
    plt.xlabel("Stock")
    plt.ylabel("Volatility (higher = riskier)")
    plt.xticks(rotation=45)
    out = os.path.join(CHARTS_FOLDER, "1_volatility_top10.png")
    plt.savefig(out, dpi=120)
    plt.close()
    print("Saved:", out)


# ----------------------------------------------------------------------
# (2) CUMULATIVE RETURN  -> line chart of top 5 performers
# ----------------------------------------------------------------------
def chart_cumulative_return(df, table):
    # The 5 best stocks by yearly return.
    top5 = table.head(5)["Ticker"].tolist()

    plt.figure(figsize=(11, 6))
    for ticker in top5:
        g = df[df["Ticker"] == ticker].sort_values("date").copy()
        # Cumulative return = compounded running total of daily returns.
        g["cumulative"] = (1 + g["daily_return"].fillna(0)).cumprod() - 1
        plt.plot(g["date"], g["cumulative"] * 100, label=ticker)

    plt.title("Cumulative Return Over Time - Top 5 Performing Stocks")
    plt.xlabel("Date")
    plt.ylabel("Cumulative Return (%)")
    plt.legend()
    plt.grid(True, alpha=0.3)
    out = os.path.join(CHARTS_FOLDER, "2_cumulative_return_top5.png")
    plt.savefig(out, dpi=120)
    plt.close()
    print("Saved:", out)


# ----------------------------------------------------------------------
# (3) SECTOR-WISE PERFORMANCE  -> bar chart of avg yearly return per sector
# ----------------------------------------------------------------------
def chart_sector_performance(table):
    sectors = pd.read_csv(SECTOR_CSV)                       # Ticker, Company, Sector
    merged = table.merge(sectors, on="Ticker", how="left")  # add sector column

    sector_avg = (merged.groupby("Sector")["yearly_return_pct"]
                        .mean().sort_values(ascending=False))

    colors = [GREEN if v > 0 else RED for v in sector_avg.values]
    plt.figure(figsize=(11, 6))
    plt.bar(sector_avg.index, sector_avg.values, color=colors)
    plt.title("Average Yearly Return by Sector")
    plt.xlabel("Sector")
    plt.ylabel("Average Yearly Return (%)")
    plt.xticks(rotation=45, ha="right")
    plt.axhline(0, color="black", linewidth=0.8)
    out = os.path.join(CHARTS_FOLDER, "3_sector_performance.png")
    plt.savefig(out, dpi=120)
    plt.close()
    print("Saved:", out)

    # Save for Power BI / Streamlit.
    sector_avg.round(2).reset_index().to_csv(
        os.path.join(OUTPUT_FOLDER, "sector_summary.csv"), index=False)
    # Also save the per-stock table WITH sector for Power BI.
    merged.to_csv(os.path.join(OUTPUT_FOLDER, "stock_summary.csv"), index=False)


# ----------------------------------------------------------------------
# (4) CORRELATION  -> heatmap of how stock close prices move together
# ----------------------------------------------------------------------
def chart_correlation(df):
    # pivot: rows = dates, columns = tickers, values = close price.
    prices = df.pivot_table(index="date", columns="Ticker", values="close")
    corr = prices.corr()     # pandas computes the correlation matrix for us

    plt.figure(figsize=(16, 13))
    sns.heatmap(corr, cmap="coolwarm", center=0, square=True,
                cbar_kws={"shrink": 0.6})
    plt.title("Stock Price Correlation Heatmap (all 50 stocks)")
    out = os.path.join(CHARTS_FOLDER, "4_correlation_heatmap.png")
    plt.savefig(out, dpi=120)
    plt.close()
    print("Saved:", out)


# ----------------------------------------------------------------------
# (5) MONTHLY TOP 5 GAINERS & LOSERS  -> 12 small charts in one figure
# ----------------------------------------------------------------------
def chart_monthly_gainers_losers(df):
    # Monthly return for each stock = % change from first to last close in a month.
    df = df.copy()
    df["month"] = df["date"].dt.to_period("M").astype(str)

    monthly = []
    for (ticker, month), g in df.groupby(["Ticker", "month"]):
        g = g.sort_values("date")
        first = g["close"].iloc[0]
        last  = g["close"].iloc[-1]
        monthly.append({"Ticker": ticker, "month": month,
                        "monthly_return_pct": (last - first) / first * 100})
    monthly = pd.DataFrame(monthly)

    months = sorted(monthly["month"].unique())

    # Draw a grid of charts: one small chart per month.
    n = len(months)
    cols = 3
    rows = (n + cols - 1) // cols
    fig, axes = plt.subplots(rows, cols, figsize=(18, 4 * rows))
    axes = axes.flatten()

    for i, month in enumerate(months):
        ax = axes[i]
        data = monthly[monthly["month"] == month].sort_values("monthly_return_pct")
        losers  = data.head(5)   # bottom 5 (most negative)
        gainers = data.tail(5)   # top 5 (most positive)
        combined = pd.concat([losers, gainers])
        colors = [RED if v < 0 else GREEN for v in combined["monthly_return_pct"]]
        ax.barh(combined["Ticker"], combined["monthly_return_pct"], color=colors)
        ax.set_title(f"{month}  (Top 5 gainers & losers)")
        ax.axvline(0, color="black", linewidth=0.8)

    # Hide any empty boxes left over in the grid.
    for j in range(n, len(axes)):
        axes[j].axis("off")

    fig.suptitle("Top 5 Gainers and Losers by Month", fontsize=16, y=1.0)
    fig.subplots_adjust(top=0.95, hspace=0.5)
    out = os.path.join(CHARTS_FOLDER, "5_monthly_gainers_losers.png")
    plt.savefig(out, dpi=110)
    plt.close()
    print("Saved:", out)

    monthly.to_csv(os.path.join(OUTPUT_FOLDER, "monthly_returns.csv"), index=False)


# ----------------------------------------------------------------------
# RUN EVERYTHING
# ----------------------------------------------------------------------
def main():
    print("=" * 60)
    print("STEP 2: Analysis and Visualisation")
    print("=" * 60)

    df = load_data()
    table = yearly_return_table(df)

    # ---- print key tables to the screen ----
    print("\nTOP 10 GREEN (BEST) STOCKS BY YEARLY RETURN")
    print(table.head(10)[["Ticker", "yearly_return_pct"]].to_string(index=False))

    print("\nTOP 10 RED (WORST) STOCKS BY YEARLY RETURN")
    print(table.tail(10)[["Ticker", "yearly_return_pct"]].to_string(index=False))

    summary = market_summary(table)
    print("\nMARKET SUMMARY")
    for k, v in summary.items():
        print(f"  {k:15s}: {v}")

    # Save the key tables as CSV (used by Streamlit and Power BI).
    table.head(10).to_csv(os.path.join(OUTPUT_FOLDER, "top10_green.csv"), index=False)
    table.tail(10).to_csv(os.path.join(OUTPUT_FOLDER, "top10_red.csv"), index=False)
    pd.DataFrame([summary]).to_csv(
        os.path.join(OUTPUT_FOLDER, "market_summary.csv"), index=False)

    # ---- make all the charts ----
    print("\nMaking charts...")
    chart_volatility(table)
    chart_cumulative_return(df, table)
    chart_sector_performance(table)
    chart_correlation(df)
    chart_monthly_gainers_losers(df)

    print("\nDone! Step 2 finished. Charts are in output/charts/")


if __name__ == "__main__":
    main()
