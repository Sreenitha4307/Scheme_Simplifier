import sqlite3
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

CSV_FILE = BASE_DIR.parent / "dataset" / "schemes" / "cleaned_schemes.csv"
DB_FILE = BASE_DIR / "schemes.db"

if not CSV_FILE.exists():
    raise FileNotFoundError(f"Cleaned dataset not found: {CSV_FILE}")

df = pd.read_csv(CSV_FILE)

conn = sqlite3.connect(DB_FILE)

df.to_sql("schemes", conn, if_exists="replace", index=False)

cursor = conn.cursor()

cursor.execute("""
CREATE INDEX IF NOT EXISTS idx_scheme_name
ON schemes(name)
""")

cursor.execute("""
CREATE INDEX IF NOT EXISTS idx_scheme_state
ON schemes(state)
""")

cursor.execute("""
CREATE INDEX IF NOT EXISTS idx_scheme_category
ON schemes(category)
""")

conn.commit()

cursor.execute("SELECT COUNT(*) FROM schemes")
total = cursor.fetchone()[0]

print("DATABASE CREATED SUCCESSFULLY")
print("Total schemes:", total)
print("Database location:", DB_FILE)

print("\nFIRST 5 SCHEMES:")

cursor.execute("""
SELECT name, state, category
FROM schemes
LIMIT 5
""")

for row in cursor.fetchall():
    print(row)

conn.close()