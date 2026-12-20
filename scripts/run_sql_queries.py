"""Run all 12 business queries and save the results to docs/03_sql_results.md.

The queries are written for PostgreSQL. This script runs them with DuckDB,
a small in-process database that understands the same SQL (CTEs, FILTER,
window functions), so you can check results even before PostgreSQL is set up.

Usage:  python scripts/run_sql_queries.py
"""
import re
from pathlib import Path

import duckdb
import pandas as pd

root = Path(__file__).resolve().parents[1]
sql_text = (root / "sql" / "01_business_questions.sql").read_text(encoding="utf-8")

# Load with pandas so 'Yes'/'No' stay as text (like in PostgreSQL), then hand the table to DuckDB.
customers_df = pd.read_csv(root / "data" / "processed" / "churn_clean.csv")
con = duckdb.connect()
con.register("customers_df", customers_df)
con.execute("CREATE TABLE customers AS SELECT * FROM customers_df")

# Each query block starts with a "-- Q01 |" style header line.
blocks = re.split(r"(?m)^-- -{10,}\n(?=-- Q\d\d)", sql_text)[1:]

out = ["# Chapter 3: SQL Results", "",
       "Results of `sql/01_business_questions.sql` (12 queries) on the clean data (7,043 customers). "
       "Money in ₹ at $1 = ₹85.", ""]

for block in blocks:
    header = re.search(r"-- (Q\d\d \|.*)", block).group(1)
    skills = re.search(r"-- Skills: (.*)", block)
    insight = re.search(r"-- INSIGHT: (.*)", block)
    query = block.split("-- INSIGHT:")[0]
    query = "\n".join(l for l in query.splitlines() if not l.startswith("-- ")).strip()
    query = query.lstrip("- \n")

    df = con.execute(query).df()

    out += [f"## {header}", ""]
    if skills:
        out += [f"*Skills: {skills.group(1)}*", ""]
    out += ["```sql", query, "```", ""]
    cols = list(df.columns)
    out.append("| " + " | ".join(cols) + " |")
    out.append("|" + "---|" * len(cols))
    for _, row in df.iterrows():
        cells = []
        for v in row:
            if isinstance(v, float):
                cells.append(f"{v:,.2f}".rstrip("0").rstrip(".") if v % 1 else f"{v:,.0f}")
            elif isinstance(v, int):
                cells.append(f"{v:,}")
            else:
                cells.append(str(v))
        out.append("| " + " | ".join(cells) + " |")
    out.append("")
    if insight:
        out += [f"> 💡 **Insight:** {insight.group(1)}", ""]

    print(f"\n=== {header}\n{df.to_string(index=False)}")

out += [
    "---", "",
    "## ⚠️ Common beginner mistakes in SQL",
    "1. **Integer division:** `SUM(churn_flag) / COUNT(*)` can return 0 in PostgreSQL, because whole number ÷ whole number gives a whole number. Multiply by `100.0` first.",
    "2. **Forgetting GROUP BY columns:** every non-aggregated column in SELECT must be in GROUP BY.",
    "3. **Using WHERE instead of HAVING:** WHERE filters rows *before* grouping; HAVING filters groups *after*.",
    "4. **Comparing unfair groups:** add-ons need internet, so Q09 only looks at internet customers.",
    "5. **Trusting tiny groups:** a 100% churn rate on 3 customers means nothing. Use `HAVING COUNT(*) >= 100`.",
    "6. **Window vs GROUP BY confusion:** `SUM() OVER ()` keeps every row and adds the total beside it; GROUP BY collapses rows.",
    "",
    "## ✅ Chapter summary",
    "**What I built:** 12 SQL queries, from basic counts to CTEs and window functions, each answering a business question with a one-line insight.",
    "",
    "**What I learned:** `AVG(flag)` gives a rate, CASE WHEN builds custom segments, CTEs make long queries readable, and window functions show each group's share of the total.",
    "",
    "**💬 Interview line:**",
    "> *\"Using window functions, I found that one segment, month-to-month customers paying by electronic check, caused 55% of all lost revenue. That turned a vague churn problem into one clear target.\"*",
    "",
]
(root / "docs" / "03_sql_results.md").write_text("\n".join(out), encoding="utf-8")
print("\nSaved docs/03_sql_results.md")
