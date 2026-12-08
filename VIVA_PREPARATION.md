# 🎤 Viva / Live Evaluation Preparation

Likely questions with short, confident answers. Say them in your own words.
Grouped from easy → technical.

---

## A. Project basics

**Q1. Explain your project in 2–3 lines.**
I analysed one year of Nifty 50 daily stock data. The data came as YAML files,
which I cleaned into CSV and a SQL database using Pandas, calculated returns,
volatility and correlation, and visualised everything in a Streamlit dashboard
and Power BI to help investors see the best and worst performers.

**Q2. What is the dataset?**
284 YAML files (one per trading day, Oct 2023–Nov 2024), each with 50 records —
one per Nifty 50 company — with Ticker, date, open, high, low, close and volume.
That's 284 × 50 = 14,200 rows.

**Q3. What is Nifty 50?**
India's benchmark stock index of the 50 largest, most-traded companies on the
NSE. If it goes up, the broad market is generally up.

**Q4. What do open/high/low/close/volume mean?**
Open = first traded price of the day, High = highest, Low = lowest, Close =
last price, Volume = number of shares traded that day.

---

## B. Data handling

**Q5. Why YAML, and how did you read it?**
YAML is a human-readable data format. I read it with Python's `yaml` library
using `yaml.safe_load()`, which turns it into Python lists and dictionaries.
I use `safe_load` (not `load`) because it's the safe version that can't run
embedded code.

**Q6. What cleaning did you do?**
Converted the date text to a real datetime, kept the needed columns, removed
duplicate rows, dropped rows with missing prices, and sorted by stock then date
so return calculations are correct.

**Q7. Why 50 CSV files?**
The requirement asks for data organised by symbol. I split the combined table
by Ticker so each company has its own CSV — easy to inspect and reuse.

**Q8. What is a DataFrame?**
A Pandas table with rows and columns, like an Excel sheet but programmable.

---

## C. The analysis & formulas

**Q9. How do you calculate daily return?**
`(today's close − yesterday's close) / yesterday's close`. In code it's
`df.groupby("Ticker")["close"].pct_change()`.

**Q10. Why `groupby("Ticker")` before pct_change?**
So each stock's return is computed only against its own previous day — without
it, the first row of one company would wrongly use the last row of another.

**Q11. What is yearly return?**
`(last close − first close) / first close × 100`. I sort by it: top 10 = green
(gainers), bottom 10 = red (losers).

**Q12. What is volatility and why does it matter?**
The standard deviation of daily returns. It measures how much the price swings.
High volatility = higher risk; low volatility = more stable stock.

**Q13. What is cumulative return?**
The compounded running total of daily returns: `(1 + daily_return).cumprod() − 1`.
It shows total growth over the year — how ₹1 invested would have grown.

**Q14. What does the correlation heatmap show?**
How stock prices move relative to each other. Correlation ranges −1 to +1.
Near +1 = they move together; near −1 = opposite; near 0 = unrelated. I compute
it with `DataFrame.corr()` on the pivoted close prices.

**Q15. How did you add sectors?**
I made `sector_data.csv` mapping each Ticker to its sector, then `merge()`d it
onto the stock table (like a SQL JOIN) and averaged returns per sector.

**Q16. How do monthly gainers/losers work?**
Group by stock and month, compute each month's return, then pick the top 5 and
bottom 5 for every month.

---

## D. SQL & database

**Q17. Which database did you use and why?**
SQLite through SQLAlchemy. It's a single file, needs no server, and makes the
project portable. I can switch to MySQL or PostgreSQL by changing just the
`create_engine()` connection string.

**Q18. How did data get into SQL?**
Pandas' `df.to_sql()` writes a DataFrame straight into a database table. I
created `stock_prices`, `stock_summary` and `sector_summary`.

**Q19. Show a SQL query you wrote.**
```sql
SELECT Sector, ROUND(AVG(yearly_return_pct),2) AS avg_return
FROM stock_summary
GROUP BY Sector
ORDER BY avg_return DESC;
```
It gives the average yearly return per sector, best first.

**Q20. What is SQLAlchemy?**
A Python library that connects to databases. The same code works across SQLite,
MySQL, PostgreSQL — only the connection URL changes.

---

## E. Visualisation & dashboard

**Q21. Difference between Matplotlib, Seaborn and Plotly?**
Matplotlib = basic static charts (saved as PNG for the report). Seaborn = built
on Matplotlib, nicer defaults (I used it for the heatmap). Plotly = interactive
charts you can hover and zoom (used inside Streamlit).

**Q22. What is Streamlit and why use it?**
A Python library that turns a script into a web app with no HTML/JS. I used it
for the interactive dashboard with filters for stocks and months.

**Q23. What does `@st.cache_data` do?**
It caches (remembers) the loaded data so Streamlit doesn't re-read the files on
every click — it keeps the app fast.

**Q24. Streamlit vs Power BI — why both?**
The requirement asks for both. Streamlit is code-driven and fully custom; Power
BI is a drag-and-drop BI tool. Both read the same CSVs so results match.

**Q25. How does Power BI use your project?**
It imports the CSVs in `output/` (Get Data → Text/CSV) and builds cards, bar
charts, a line chart and a correlation matrix on them.

---

## F. Code quality & general

**Q26. Why split into step1/step2/step3?**
Modular design — each file does one job (extract, analyse, load). Easier to
read, test, fix and explain. This matches the "maintainable" evaluation metric.

**Q27. Did you follow coding standards?**
Yes — PEP 8: clear names, small functions, comments, and
`if __name__ == "__main__":` so each script runs independently.

**Q28. What challenges did you face?**
The data was spread across 284 files and grouped by date, not by stock, so I had
to combine everything and regroup by Ticker, and sort by date before computing
returns so they'd be correct.

**Q29. How would you extend this project?**
Add moving averages / RSI indicators, live data via an API, a prediction model,
and automatic daily refresh.

**Q30. Key insight from your results?**
45 of 50 stocks were green over the year. TRENT was the top gainer (~+223%) and
INDUSINDBK the worst (~−30%); Consumer Services led the sectors.

---

## G. Quick 10-second definitions (rapid fire)

- **Pandas** – library for tables/data analysis in Python.
- **groupby** – split data into groups and compute per group.
- **merge** – join two tables on a common column (like SQL JOIN).
- **pivot_table** – reshape data (rows ↔ columns).
- **pct_change** – percentage change from the previous row.
- **std** – standard deviation (spread/volatility).
- **corr** – correlation between columns (−1 to +1).
- **to_sql / read_sql** – write/read a DataFrame to/from SQL.
- **cache** – store a result to avoid recomputing it.

---

## H. Demo flow during evaluation (do this live)

1. Show the `data/` folder → "raw YAML, grouped by month."
2. Run `step1` → "cleaned into 50 CSVs."
3. Run `step2` → show the 5 charts in `output/charts/`.
4. Run `step3` → show the SQL queries printing results.
5. `streamlit run app.py` → click filters, hover charts.
6. Open README → show workflow diagram and results.

Stay calm, explain the *flow* first, then details. You've got this. 👍
