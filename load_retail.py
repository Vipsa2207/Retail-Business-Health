"""
load_retail.py - loads UCI Online Retail II into one SQLite database.
Run from inside the Retail-Business-Health folder:  python load_retail.py
"""
import sqlite3
import pandas as pd

EXCEL_FILE = "data/online_retail_II.xlsx"
DB_FILE = "data/retail.db"   # inside data/, so .gitignore keeps it off GitHub

# The file has two sheets (2009-2010 and 2010-2011). sheet_name=None reads both.
print("Reading the Excel file... (a few minutes)")
sheets = pd.read_excel(EXCEL_FILE, sheet_name=None)
for name, sheet in sheets.items():
    print(f"  {name}: {len(sheet):,} rows")

df = pd.concat(sheets.values(), ignore_index=True)

# Simple column names make SQL easier to write.
df = df.rename(columns={
    "Invoice": "invoice",
    "StockCode": "stock_code",
    "Description": "description",
    "Quantity": "quantity",
    "InvoiceDate": "invoice_date",
    "Price": "price",
    "Customer ID": "customer_id",
    "Country": "country",
})

# Keep codes as text: cancelled invoices start with "C", and some stock codes have letters.
df["invoice"] = df["invoice"].astype(str)
df["stock_code"] = df["stock_code"].astype(str)

print(f"Total rows: {len(df):,}")

con = sqlite3.connect(DB_FILE)
df.to_sql("transactions", con, if_exists="replace", index=False, chunksize=50_000)

# Indexes make queries on customers, invoices and dates faster.
con.execute("CREATE INDEX IF NOT EXISTS idx_customer ON transactions(customer_id)")
con.execute("CREATE INDEX IF NOT EXISTS idx_invoice ON transactions(invoice)")
con.execute("CREATE INDEX IF NOT EXISTS idx_date ON transactions(invoice_date)")
con.commit()

count = con.execute("SELECT COUNT(*) FROM transactions").fetchone()[0]
print(f"Done. data/retail.db has {count:,} rows (expected 1,067,371).")
con.close()