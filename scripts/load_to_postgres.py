"""Load the clean churn data into PostgreSQL.

Usage (PowerShell, with .venv switched on):
    $env:PGPASSWORD = "your_postgres_password"
    python scripts/load_to_postgres.py

Why an environment variable? So your password never gets typed into code
or uploaded to GitHub by accident.
"""
import os
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text

HOST = os.getenv("PGHOST", "localhost")
PORT = os.getenv("PGPORT", "5432")
USER = os.getenv("PGUSER", "postgres")
PASSWORD = os.getenv("PGPASSWORD")
DATABASE = os.getenv("PGDATABASE", "subscribeco")

if not PASSWORD:
    raise SystemExit("Set your password first:  $env:PGPASSWORD = 'your_password'")

root = Path(__file__).resolve().parents[1]
df = pd.read_csv(root / "data" / "processed" / "churn_clean.csv")

engine = create_engine(f"postgresql+psycopg2://{USER}:{PASSWORD}@{HOST}:{PORT}/{DATABASE}")

# Create the table with proper types (from sql/00_create_table.sql), then append the rows.
create_sql = (root / "sql" / "00_create_table.sql").read_text(encoding="utf-8")
ddl = create_sql.split("-- 3. Load the CSV")[0]          # only the DROP/CREATE part
with engine.begin() as conn:
    for statement in ddl.split(";"):
        lines = [l for l in statement.splitlines() if l.strip() and not l.strip().startswith("--")]
        if lines:
            conn.execute(text(statement))

df.to_sql("customers", engine, if_exists="append", index=False)

with engine.connect() as conn:
    n = conn.execute(text("SELECT COUNT(*) FROM customers")).scalar()
print(f"Loaded {n:,} rows into table 'customers' in database '{DATABASE}'.")
