# 🧑‍🏫 Technical Code Explanation (for the Live Evaluation)

This file explains **every part of the code in simple words**, so you can
confidently walk the evaluator through it. Read it top to bottom once, then
you'll be able to explain any file they point at.

**Golden rule for the viva:** explain the *flow* first (YAML → CSV → analysis →
database → dashboard), then zoom into one file. Don't memorise — understand the
*why*.

---

## 0. One-line summary to open with

> "I take one year of Nifty 50 stock data stored in YAML files, clean it with
> Pandas into CSV and a SQL database, calculate returns, volatility and
> correlation, and show everything in an interactive Streamlit dashboard and
> Power BI."

---

## 1. The Data (know this cold)

- Raw data = **YAML files**, grouped into month folders inside `data/`.
- There are **284 files** (one per trading day).
- Each file holds a **list of 50 records** (one per Nifty 50 company).
- Each record has 8 fields:
  `Ticker, date, month, open, high, low, close, volume`.
- So total rows = **284 days × 50 stocks = 14,200 rows**.

**OHLC meaning** (they may ask): Open = first price of the day, High =
highest, Low = lowest, Close = last price, Volume = number of shares traded.

---

## 2. STEP 1 — `step1_extract_yaml_to_csv.py`

**Purpose:** turn messy YAML into clean CSV, organised by symbol (50 files).

**Flow of the file:**
1. `read_all_yaml_files()` — uses `glob` to find every `.yaml` file, opens each
   with `yaml.safe_load()` (which turns YAML text into Python lists/dicts), and
   collects all rows into one big list.
2. `pd.DataFrame(rows)` — turns that list of dictionaries into a **table**.
3. `clean_data()` — the **data cleaning** step:
   - `pd.to_datetime(...)` converts the date text into a real date type.
   - keep only the needed columns in a tidy order.
   - `drop_duplicates()` removes repeated rows.
   - `dropna()` removes rows with missing prices.
   - `sort_values(["Ticker","date"])` so each stock is in date order (this
     matters because returns depend on the *previous* day).
4. `save_csv_files()` — loops over each ticker, filters its rows, and writes a
   CSV. Also writes one **combined** `all_stocks.csv` used by the next step.

**Why `safe_load` and not `load`?** `safe_load` only reads plain data and
cannot run hidden code — it's the safe, standard choice.

**Line they might point to:**
`df.groupby("Ticker")` later — groupby means "split the table into groups, one
per company, so calculations never mix two companies".

---

## 3. STEP 2 — `step2_analysis_and_charts.py`

**Purpose:** all the required metrics and the 5 charts.

**The one line that powers everything:**
```python
df["daily_return"] = df.groupby("Ticker")["close"].pct_change()
```
`pct_change()` computes `(today − yesterday) / yesterday` for the close price.
`groupby("Ticker")` makes sure the first day of one company doesn't use the
last day of another company.

Now each analysis:

### (A) Yearly return & market summary — `yearly_return_table()`
For each stock: `(last_close − first_close) / first_close × 100`.
Sort descending → **top 10 = green**, bottom 10 = **red**.
Market summary counts how many are positive vs negative, and averages the
price and volume across all 50 stocks.

### (1) Volatility — `chart_volatility()`
Volatility = `daily_return.std()` (standard deviation).
A bigger number = the price swings more = **riskier** stock.
We bar-chart the 10 highest.

### (2) Cumulative return — `chart_cumulative_return()`
```python
(1 + daily_return).cumprod() - 1
```
This compounds the daily returns into a running total — it shows how ₹1 would
have grown. Plotted as a line for the top 5 performers.

### (3) Sector performance — `chart_sector_performance()`
`merge()` joins the stock table with `sector_data.csv` on `Ticker` (like a SQL
JOIN). Then `groupby("Sector").mean()` gives the average return per sector.

### (4) Correlation — `chart_correlation()`
`pivot_table(index=date, columns=Ticker, values=close)` reshapes the data so
each column is one stock's price over time. `.corr()` gives a 50×50 matrix of
correlation coefficients (−1 to +1). `seaborn.heatmap` colours it:
red = move together, blue = move oppositely.

### (5) Monthly gainers/losers — `chart_monthly_gainers_losers()`
Group by `(Ticker, month)`, compute each month's return
`(last − first)/first`, then per month take the top 5 and bottom 5. All 14
months are drawn as a grid of small bar charts.

**Why save PNGs AND CSVs?** PNGs go into the report/README; the CSVs feed
Streamlit and Power BI.

---

## 4. STEP 3 — `step3_load_to_database.py`

**Purpose:** put the clean data into a **SQL database** (a deliverable).

- `create_engine("sqlite:///output/stock_analysis.db")` — SQLAlchemy's single
  connection object. SQLite = database in one file, no server needed.
- `df.to_sql("table_name", engine, if_exists="replace")` — Pandas writes the
  DataFrame straight into a SQL table.
- Then `pd.read_sql(query, engine)` runs real **SQL queries** to prove the data
  is queryable (top 5 stocks, average per sector, green vs red count).

**If asked "why not MySQL?"** → SQLite keeps the project portable (runs
anywhere with zero setup). Switching to MySQL/PostgreSQL is **one line**: just
change the `create_engine()` URL; SQLAlchemy handles the rest.

**SQL concepts shown:** `SELECT`, `ORDER BY`, `LIMIT`, `GROUP BY`, `AVG`,
`SUM`, `CASE WHEN` (conditional counting).

---

## 5. `app.py` — the Streamlit dashboard

**Purpose:** interactive web app, no coding needed by the viewer.

- `st.set_page_config(...)` — page title and wide layout.
- `@st.cache_data` — a decorator that **remembers** the loaded data so the app
  doesn't re-read files on every click (keeps it fast).
- `st.metric(...)` — the big summary cards.
- `st.columns(...)` — place charts side by side.
- `px.bar / px.line / px.imshow` — Plotly charts you can **hover** over.
- `st.multiselect` / `st.selectbox` — let the user pick stocks / a month; the
  chart updates instantly. This is the "interactive" part Streamlit adds over
  static Matplotlib images.

**How Streamlit works (one sentence):** it re-runs the whole script top to
bottom every time you interact, and `cache_data` stops the slow parts from
repeating.

---

## 6. Design choices you can defend

| Choice | Why |
|--------|-----|
| Pandas | industry standard for tabular data; fast, readable |
| Modular functions | easy to maintain and test (evaluation metric) |
| SQLite via SQLAlchemy | portable, and swappable to MySQL in one line |
| Matplotlib for reports, Plotly for app | static images for PDF, interactive for web |
| `groupby` everywhere | guarantees per-stock calculations never mix companies |
| Heavy comments + PEP 8 | code is maintainable and explainable |

---

## 7. 30-second script to present the project

> "The data came as 284 YAML files, one per day, each with 50 stocks. In Step 1
> I read and cleaned them with Pandas and saved 50 CSVs plus a combined file.
> In Step 2 I calculated daily and yearly returns, volatility, cumulative
> returns, sector averages and a correlation matrix, and saved five charts. In
> Step 3 I loaded the clean data into a SQL database and ran queries on it.
> Finally I built a Streamlit dashboard — and the same CSVs also feed Power BI —
> so an investor can see the best and worst stocks, risk, and sector trends
> interactively."
