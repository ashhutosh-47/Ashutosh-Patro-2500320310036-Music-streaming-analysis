import sqlite3
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "music_streaming.db"
SCHEMA_PATH = BASE_DIR / "sql" / "schema.sql"
QUERIES_PATH = BASE_DIR / "sql" / "queries.sql"
CLEAN_DIR = BASE_DIR / "data" / "clean"
OUT_DIR = BASE_DIR / "reports" / "query_results"
OUT_DIR.mkdir(parents=True, exist_ok=True)

schema_sql = SCHEMA_PATH.read_text(encoding="utf-8").strip()
queries_sql = QUERIES_PATH.read_text(encoding="utf-8").strip()
if not schema_sql or not queries_sql:
    raise ValueError("sql/schema.sql or sql/queries.sql is empty. Save both files first.")

conn = sqlite3.connect(DB_PATH)
conn.execute("PRAGMA foreign_keys = ON;")

# 1. Execute schema.sql
conn.executescript(schema_sql)

# 2. Load cleaned CSVs in parent -> child order
for table in ["dim_date", "dim_users", "dim_tracks", "fact_streams"]:
    df = pd.read_csv(CLEAN_DIR / f"{table}.csv")
    df.to_sql(table, conn, if_exists="append", index=False)
    print(f"Loaded {len(df):,} rows into {table}")

# 3. Parse and run each query in sql/queries.sql
blocks = [b.strip() for b in queries_sql.split("-- @name:") if b.strip()]
for block in blocks:
    lines = block.splitlines()
    query_name = lines[0].strip()
    query_sql = "\n".join(lines[1:]).strip()
    result_df = pd.read_sql_query(query_sql, conn)
    out_file = OUT_DIR / f"{query_name}.csv"
    result_df.to_csv(out_file, index=False)
    print(f"Saved {query_name}.csv ({len(result_df)} rows)")

conn.close()
print("SQLite build and query exports finished!")