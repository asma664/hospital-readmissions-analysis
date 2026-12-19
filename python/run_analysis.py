"""
Runs every query in sql/analysis.sql against the clean tables in tableau_data/.
Uses an in-memory SQLite database, so no database setup is needed.

Usage:  python python/run_analysis.py
"""
import re
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
TABLES = {
    "rc": "readmissions_by_hospital_condition.csv",
    "hs": "hospital_summary.csv",
    "ss": "state_summary.csv",
}

con = sqlite3.connect(":memory:")
for name, file in TABLES.items():
    df = pd.read_csv(ROOT / "tableau_data" / file, low_memory=False,
                     dtype={"Facility ID": str, "ZIP Code": str})
    df.to_sql(name, con, index=False)

sql = (ROOT / "sql" / "analysis.sql").read_text(encoding="utf-8")
titles = re.findall(r"^-- (Q\d+\..*)$", sql, flags=re.M)
queries = [q for q in re.sub(r"--.*", "", sql).split(";") if q.strip()]

for title, query in zip(titles, queries):
    print(title)
    print(pd.read_sql(query, con).to_string(index=False), end="\n\n")
