# Run the SQL files, save the aggregate results, and cross-check against pandas.
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "processed"
engine = create_engine("postgresql+psycopg2://postgres@localhost:5432/findex_db")

results = {}
for sql in sorted((ROOT / "sql").glob("0[1-9]_*.sql")):
    # text() because the queries contain a literal % ("poorest 40%")
    df = pd.read_sql(text(sql.read_text()), engine)
    # these outputs are committed, so they must hold aggregates only
    assert not {"respondent_id", "wgt", "age"} & set(df.columns)
    assert len(df) < 100
    # a group with fewer than 30 respondents must show no share
    n_col = next(c for c in ("n", "n_answered", "n_a") if c in df.columns)
    share_cols = [c for c in df.columns if c.startswith("pct_")]
    assert df.loc[df[n_col] < 30, share_cols].isna().all().all()
    df.to_csv(OUT / f"sql_{sql.stem}.csv", index=False)
    results[sql.stem] = df
    print(f"{sql.name}: {len(df)} rows")

seg = results["01_segments"]
print("\n-- segments\n" + seg.to_string(index=False))
print("\n-- gaps\n" + results["02_gaps"].to_string(index=False))
print("\n-- barriers\n" + results["03_barriers"].to_string(index=False))
print("\n-- usage\n" + results["04_usage"].to_string(index=False))

# the three account types must add up to 100 (each is rounded to 0.1)
total = seg[["pct_fin_inst", "pct_mobile_only", "pct_no_account"]].sum(axis=1).dropna()
assert ((total - 100).abs() <= 0.2).all()
assert ((seg.pct_fin_inst + seg.pct_mobile_only - seg.pct_account).abs().dropna() <= 0.2).all()

# cross-check two results against pandas on the clean file
c = pd.read_csv(OUT / "clean_respondents.csv")
women = c[c.is_female == 1]
pandas_women = 100 * (women.wgt * women.account).sum() / women.wgt.sum()
sql_women = seg.query("dimension == 'gender' and segment == 'women'").pct_account.iloc[0]
assert abs(pandas_women - float(sql_women)) <= 0.05

asked = c[(c.account_fin == 0) & c.reason_lack_money.notna()]
pandas_money = 100 * (asked.wgt * asked.reason_lack_money).sum() / asked.wgt.sum()
bar = results["03_barriers"]
sql_money = bar.query("grp == 'no account at a financial institution' and reason == 'lack money'").pct_yes.iloc[0]
assert abs(pandas_money - float(sql_money)) <= 0.05
print(f"\ncross-check ok: women with an account {pandas_women:.1f}%, 'lack money' among no-fin-account {pandas_money:.1f}%")
