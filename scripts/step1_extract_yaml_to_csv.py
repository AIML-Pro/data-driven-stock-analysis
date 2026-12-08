"""
========================================================================
STEP 1 : DATA EXTRACTION & TRANSFORMATION  (YAML  ->  CSV)
========================================================================

WHAT THIS SCRIPT DOES (in plain English)
----------------------------------------
Our raw data is stored in YAML files inside the "data" folder.
The folder is organised like this:

    data/
      2023-10/
         2023-10-03_05-30-00.yaml
         2023-10-04_05-30-00.yaml
         ...
      2023-11/
         ...

Each YAML file holds ONE trading day, and inside it there is a list of
50 records (one for every Nifty-50 company) that looks like this:

    - Ticker: SBIN
      close: 602.95
      date: '2023-10-03 05:30:00'
      high: 604.9
      low: 589.6
      month: 2023-10
      open: 596.6
      volume: 15322196

The project requirement says:
  "Extract this data from the YAML files and transform it into CSV
   format, organised by symbols. This will result in 50 CSV files,
   one for each symbol."

So this script does TWO things:
  1. Reads every YAML file and puts all rows into ONE big table.
  2. Splits that big table by company (Ticker) and saves 50 CSV files,
     plus one combined CSV that we use later for analysis.
"""

# ----------------------------------------------------------------------
# 1. IMPORT THE TOOLS WE NEED
# ----------------------------------------------------------------------
import os          # to work with folders and file paths
import glob        # to find all files that match a pattern (e.g. *.yaml)
import yaml        # to read YAML files
import pandas as pd  # pandas = the main library for working with tables


# ----------------------------------------------------------------------
# 2. DEFINE WHERE THINGS ARE (folder paths)
# ----------------------------------------------------------------------
# __file__ is this script. We go one level up to reach the project root,
# so the script works no matter where it is run from (this makes it
# "portable", which the evaluation asks for).
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_FOLDER      = os.path.join(PROJECT_ROOT, "data")                 # input YAML
SYMBOL_CSV_FOLDER = os.path.join(PROJECT_ROOT, "output", "symbol_csv") # 50 CSVs
COMBINED_CSV      = os.path.join(PROJECT_ROOT, "output", "all_stocks.csv")

# Make sure the output folder exists (create it if it does not).
os.makedirs(SYMBOL_CSV_FOLDER, exist_ok=True)


# ----------------------------------------------------------------------
# 3. READ EVERY YAML FILE INTO ONE BIG LIST OF ROWS
# ----------------------------------------------------------------------
def read_all_yaml_files():
    """Loop through all YAML files and collect every row into a list."""

    # glob finds every .yaml file in every month folder.
    # The '**' means "look inside sub-folders too".
    search_pattern = os.path.join(DATA_FOLDER, "**", "*.yaml")
    yaml_files = sorted(glob.glob(search_pattern, recursive=True))

    print(f"Found {len(yaml_files)} YAML files to read...")

    all_rows = []  # an empty list we will fill with dictionaries

    for file_path in yaml_files:
        # Open the file and let the yaml library turn it into Python data.
        with open(file_path, "r") as f:
            day_records = yaml.safe_load(f)   # this is a list of 50 dicts

        # Add every record of this day into our master list.
        if day_records:                       # safety check (skip empty files)
            all_rows.extend(day_records)

    print(f"Collected {len(all_rows)} rows in total.")
    return all_rows


# ----------------------------------------------------------------------
# 4. CLEAN THE DATA  (data cleaning step the project asks for)
# ----------------------------------------------------------------------
def clean_data(df):
    """Make the table tidy: fix the date, sort it, remove bad rows."""

    # Convert the 'date' text into a real date type so we can sort by it.
    df["date"] = pd.to_datetime(df["date"])

    # Keep only the columns we actually need, in a sensible order.
    df = df[["Ticker", "date", "month", "open", "high", "low", "close", "volume"]]

    # Remove duplicate rows (same ticker on the same date), if any exist.
    df = df.drop_duplicates(subset=["Ticker", "date"])

    # Remove rows where important numbers are missing.
    df = df.dropna(subset=["close", "open", "high", "low", "volume"])

    # Sort so that each company's rows are in date order (needed for returns).
    df = df.sort_values(["Ticker", "date"]).reset_index(drop=True)

    return df


# ----------------------------------------------------------------------
# 5. SAVE 50 CSV FILES (one per company) + one combined CSV
# ----------------------------------------------------------------------
def save_csv_files(df):
    """Write one CSV per Ticker and also one combined CSV."""

    # groupby("Ticker") splits the big table into 50 small tables.
    tickers = df["Ticker"].unique()
    for ticker in tickers:
        one_company = df[df["Ticker"] == ticker]

        # '/' and '&' are not allowed in file names, so replace them.
        safe_name = ticker.replace("/", "-").replace("&", "and")
        out_path = os.path.join(SYMBOL_CSV_FOLDER, f"{safe_name}.csv")
        one_company.to_csv(out_path, index=False)

    print(f"Saved {len(tickers)} symbol CSV files in: {SYMBOL_CSV_FOLDER}")

    # Also save the single combined file used by the analysis script.
    df.to_csv(COMBINED_CSV, index=False)
    print(f"Saved combined CSV: {COMBINED_CSV}")


# ----------------------------------------------------------------------
# 6. RUN EVERYTHING IN ORDER
# ----------------------------------------------------------------------
def main():
    print("=" * 60)
    print("STEP 1: Extracting YAML data and converting to CSV")
    print("=" * 60)

    rows = read_all_yaml_files()          # 1) read
    df = pd.DataFrame(rows)               # 2) turn list of dicts into a table
    df = clean_data(df)                   # 3) clean
    save_csv_files(df)                    # 4) save

    print("\nDone! Step 1 finished successfully.")
    print(f"Total companies : {df['Ticker'].nunique()}")
    print(f"Date range      : {df['date'].min().date()}  to  {df['date'].max().date()}")


# This line means: only run main() when we start the file directly
# (good Python practice, PEP-8 friendly).
if __name__ == "__main__":
    main()
