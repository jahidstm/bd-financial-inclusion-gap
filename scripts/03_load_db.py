# Load the clean respondent table into PostgreSQL. The password comes from pgpass.conf, not from this file.
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parents[1]
engine = create_engine("postgresql+psycopg2://postgres@localhost:5432/findex_db")

df = pd.read_csv(ROOT / "data" / "processed" / "clean_respondents.csv")
# flags with missing values arrive as floats; keep them whole numbers with NULLs
for col in df.columns:
    if df[col].dtype == "float64" and col != "wgt":
        df[col] = df[col].astype("Int64")

with engine.begin() as conn:
    conn.exec_driver_sql((ROOT / "sql" / "00_schema.sql").read_text())
    df.to_sql("respondents", conn, if_exists="append", index=False)
    rows = conn.execute(text("SELECT COUNT(*) FROM respondents")).scalar()
    assert rows == len(df) == 1000
    sql_share = conn.execute(text("SELECT 100 * SUM(wgt * account) / SUM(wgt) FROM respondents")).scalar()
    pandas_share = 100 * (df.wgt * df.account).sum() / df.wgt.sum()
    assert abs(float(sql_share) - pandas_share) < 1e-6
    print(f"respondents: {rows} rows, weighted account share {float(sql_share):.1f}%")
