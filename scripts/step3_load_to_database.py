"""
========================================================================
STEP 3 : LOAD THE CLEAN DATA INTO A SQL DATABASE
========================================================================

WHAT THIS SCRIPT DOES
---------------------
The project deliverable asks for a "SQL Database containing clean and
processed data". This script takes the CSV files we created and loads
them into a SQL database using SQLAlchemy.

We use SQLite here because it needs NO installation and NO server - the
whole database is just a single file (stock_analysis.db). This makes the
project "portable" (runs the same on any computer), which the evaluation
rewards.

>>> HOW TO SWITCH TO MySQL / PostgreSQL (if the evaluator asks) <<<
Just change the ENGINE line below. SQLAlchemy keeps the rest identical:

    # MySQL:
    engine = create_engine("mysql+pymysql://user:password@localhost/stockdb")
    # PostgreSQL:
    engine = create_engine("postgresql://user:password@localhost/stockdb")

TABLES CREATED
--------------
  stock_prices   -> every daily row (the full cleaned data)
  stock_summary  -> one row per stock (yearly return, volatility, sector)
  sector_summary -> one row per sector (average yearly return)

After loading, we run a few example SQL queries to prove the data is there.
"""

import os
import pandas as pd
from sqlalchemy import create_engine, text


PROJECT_ROOT  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_FOLDER = os.path.join(PROJECT_ROOT, "output")
DB_PATH       = os.path.join(OUTPUT_FOLDER, "stock_analysis.db")


def main():
    print("=" * 60)
    print("STEP 3: Loading data into a SQL database")
    print("=" * 60)

    # create_engine is the single "connection" object to the database.
    # "sqlite:///...path..." tells SQLAlchemy to use a SQLite file.
    engine = create_engine(f"sqlite:///{DB_PATH}")

    # ---- Load each CSV into a table. 'replace' = recreate table each run. ----
    prices  = pd.read_csv(os.path.join(OUTPUT_FOLDER, "all_stocks.csv"))
    summary = pd.read_csv(os.path.join(OUTPUT_FOLDER, "stock_summary.csv"))
    sector  = pd.read_csv(os.path.join(OUTPUT_FOLDER, "sector_summary.csv"))

    prices.to_sql("stock_prices",   engine, if_exists="replace", index=False)
    summary.to_sql("stock_summary",  engine, if_exists="replace", index=False)
    sector.to_sql("sector_summary", engine, if_exists="replace", index=False)

    print(f"Database created at: {DB_PATH}")
    print(f"  stock_prices  : {len(prices):,} rows")
    print(f"  stock_summary : {len(summary):,} rows")
    print(f"  sector_summary: {len(sector):,} rows")

    # ------------------------------------------------------------------
    # EXAMPLE SQL QUERIES (these show the SQL skill for the evaluation)
    # ------------------------------------------------------------------
    print("\nExample query 1 - Top 5 stocks by yearly return:")
    q1 = """
        SELECT Ticker, yearly_return_pct
        FROM stock_summary
        ORDER BY yearly_return_pct DESC
        LIMIT 5;
    """
    print(pd.read_sql(q1, engine).to_string(index=False))

    print("\nExample query 2 - Average yearly return per sector:")
    q2 = """
        SELECT Sector, ROUND(AVG(yearly_return_pct), 2) AS avg_return
        FROM stock_summary
        GROUP BY Sector
        ORDER BY avg_return DESC;
    """
    print(pd.read_sql(q2, engine).to_string(index=False))

    print("\nExample query 3 - How many green vs red stocks:")
    q3 = """
        SELECT
            SUM(CASE WHEN yearly_return_pct > 0 THEN 1 ELSE 0 END) AS green_stocks,
            SUM(CASE WHEN yearly_return_pct <= 0 THEN 1 ELSE 0 END) AS red_stocks
        FROM stock_summary;
    """
    print(pd.read_sql(q3, engine).to_string(index=False))

    print("\nDone! Step 3 finished. SQL database is ready.")


if __name__ == "__main__":
    main()
