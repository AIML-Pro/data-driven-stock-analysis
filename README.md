# 📈 Data-Driven Stock Analysis (Nifty 50)

Organising, cleaning and visualising one year of **Nifty 50** daily stock data
(Oct 2023 → Nov 2024). The project reads raw **YAML** files, cleans them into
**CSV** and a **SQL database**, runs the required analysis, and presents the
results in an interactive **Streamlit** dashboard (and Power BI).

**Domain:** Finance / Data Analytics
**Skills:** Python, Pandas, SQL (SQLAlchemy), Statistics, Matplotlib/Seaborn/Plotly, Streamlit, Power BI

---

## 1. Project Workflow (the big picture)

```
 RAW DATA (YAML, by month)              284 files, 50 stocks each
        │
        ▼
 STEP 1  step1_extract_yaml_to_csv.py   read + clean  →  50 symbol CSVs + all_stocks.csv
        │
        ▼
 STEP 2  step2_analysis_and_charts.py   metrics + 5 charts (PNG) + summary CSVs
        │
        ▼
 STEP 3  step3_load_to_database.py      load clean data into SQL (SQLite) + run queries
        │
        ├──────────────► app.py              Streamlit interactive dashboard
        └──────────────► Power BI            open the CSVs in output/ (see section 6)
```

---

## 2. Folder Structure

```
Data driven stock analysis/
├── data/                       # RAW input: YAML files grouped by month (given)
├── sector_data.csv             # maps each stock to its sector
├── requirements.txt            # Python libraries needed
├── scripts/
│   ├── step1_extract_yaml_to_csv.py   # YAML  -> CSV  (extract + clean)
│   ├── step2_analysis_and_charts.py   # analysis + charts
│   └── step3_load_to_database.py      # CSV  -> SQL database
├── app.py                      # Streamlit dashboard
├── output/                     # EVERYTHING the scripts create
│   ├── symbol_csv/             # 50 CSV files, one per stock
│   ├── charts/                 # 5 PNG charts
│   ├── all_stocks.csv          # combined clean data
│   ├── stock_summary.csv       # one row per stock (return, volatility, sector)
│   ├── sector_summary.csv      # avg return per sector
│   ├── market_summary.csv      # green/red counts, averages
│   ├── top10_green.csv / top10_red.csv
│   ├── monthly_returns.csv
│   └── stock_analysis.db       # SQLite database
├── README.md
├── CODE_EXPLANATION.md         # line-by-line technical explanation (for viva)
└── VIVA_PREPARATION.md         # likely questions + answers
```

---

## 3. How to Run (step by step)

**1) Install the libraries** (once):
```bash
pip install -r requirements.txt
```

**2) Run the three scripts in order:**
```bash
python scripts/step1_extract_yaml_to_csv.py
python scripts/step2_analysis_and_charts.py
python scripts/step3_load_to_database.py
```

**3) Launch the dashboard:**
```bash
streamlit run app.py
```
A browser tab opens automatically with the interactive dashboard.

---

## 4. What Each Analysis Answers

| # | Analysis | Question it answers | Chart |
|---|----------|--------------------|-------|
| A | Top 10 Green / Red | Best & worst stocks of the year | Bar |
| A | Market Summary | How many stocks rose vs fell? Average price & volume? | Cards |
| 1 | Volatility | Which stocks are the riskiest (price swings)? | Bar |
| 2 | Cumulative Return | How did the top performers grow over the year? | Line |
| 3 | Sector Performance | Which industries did best? | Bar |
| 4 | Correlation | Which stocks move together? | Heatmap |
| 5 | Monthly Gainers/Losers | Who led/lagged each month? | Bar grid |

---

## 5. Key Formulas (used in the code)

- **Daily return** = `(today_close − yesterday_close) / yesterday_close`
- **Yearly return** = `(last_close − first_close) / first_close`
- **Volatility** = standard deviation of daily returns
- **Cumulative return** = `(1 + daily_return).cumprod() − 1`
- **Correlation** = `pandas.DataFrame.corr()` on daily close prices

---

## 6. Power BI Dashboard

Power BI reads the CSV files this project produces:

1. Open **Power BI Desktop → Get Data → Text/CSV**.
2. Load these files from the `output/` folder:
   - `stock_summary.csv` (per-stock return, volatility, sector)
   - `sector_summary.csv` (per-sector average return)
   - `monthly_returns.csv` (monthly returns)
   - `all_stocks.csv` (full daily prices for time charts)
3. Build the same visuals as the Streamlit app:
   - Cards for green/red counts and averages
   - Bar charts for top 10 gainers/losers and sectors
   - Line chart for cumulative/price over time
   - Matrix/heatmap for correlation

> The same clean data powers both dashboards, so the numbers always match.

---

## 7. Main Results (this dataset)

- **45 green** stocks vs **5 red** stocks over the year.
- **Best performer:** TRENT (~+223%). **Worst:** INDUSINDBK (~−30%).
- **Best sector:** Consumer Services; **weakest:** Consumer Goods / Financial Services.

---

## 8. Tech Notes

- Database is **SQLite** (a single file, no server) so the project is portable.
  To use **MySQL/PostgreSQL**, change one line in `step3_load_to_database.py`
  (the `create_engine(...)` URL) — the rest stays the same.
- Code follows **PEP 8**, is **modular** (one function per task) and
  heavily commented so it is easy to maintain and explain.
