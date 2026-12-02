"""Profile the Global Findex 2021 Bangladesh file before cleaning.

Run: python scripts/01_profile.py
"""
from pathlib import Path

import pandas as pd

RAW = Path(__file__).resolve().parents[1] / "data" / "raw" / "micro_bgd.dta"
PUBLISHED_ACCOUNT = 53  # % of adults with an account, Findex 2021 Bangladesh (World Bank)

KEY = ["account", "account_mob", "account_fin", "female", "educ", "inc_q", "urbanicity_f2f",
       "emp_in", "saved", "borrowed", "anydigpayment", "merchantpay_dig", "mobileowner",
       "internetaccess"] + [f"fin11{c}" for c in "abcdefgh"]


def section(title):
    print(f"\n=== {title} ===")


# raw codes for the maths, labelled copy for readable output
with pd.read_stata(RAW, iterator=True) as r:
    labels = r.variable_labels()
    df = r.read(convert_categoricals=False)
lab = pd.read_stata(RAW)
w = df["wgt"]


def wpct(mask):
    return 100 * w[mask].sum() / w.sum()


assert df.shape == (1000, 114), df.shape
assert (w > 0).all()

section("1. Variables (name | label | type | missing | distinct)")
for c in df.columns:
    print(f"{c} | {labels.get(c)} | {df[c].dtype} | {df[c].isna().sum()} | {df[c].nunique()}")

section("2. Columns to look at")
print("all missing:", [c for c in df if df[c].isna().all()])
print("one value only:", [c for c in df if df[c].nunique() == 1 and not df[c].isna().all()])
print("survey design columns (psu, strata, cluster, region):",
      [c for c in df if any(k in c.lower() for k in ["psu", "strat", "cluster", "region"])])

section("3. Weight")
print(f"min {w.min():.3f}, max {w.max():.3f}, sum {w.sum():.1f}, mean {w.mean():.3f}")
print(f"Kish effective n: {w.sum() ** 2 / (w ** 2).sum():.1f} of {len(df)}")

section("4. Key variables: counts and weighted % (labelled values)")
for c in KEY:
    counts = lab[c].value_counts(dropna=False, sort=False)
    parts = [f"{k}: n={n}, w={wpct(lab[c].eq(k) if pd.notna(k) else lab[c].isna()):.1f}%"
             for k, n in counts.items()]
    print(f"{c} ({labels[c]})\n   " + "\n   ".join(parts))

section("5. Account ownership against the published figure")
mine = 100 * (w * df["account"]).sum() / w.sum()
print(f"weighted account share: {mine:.1f}%, published: {PUBLISHED_ACCOUNT}%, "
      f"difference {mine - PUBLISHED_ACCOUNT:+.1f} points")
print("account = account_fin or account_mob in every row:",
      bool(((df.account == 1) == ((df.account_fin == 1) | (df.account_mob == 1))).all()))
print(pd.crosstab(df["account_fin"], df["account_mob"], rownames=["account_fin"], colnames=["account_mob"]))

section("6. Who was asked why they have no account (fin11)")
asked = df["fin11a"].notna()
print("asked:", asked.sum())
print("no account at all (account=0):", (asked & (df.account == 0)).sum(), "of", (df.account == 0).sum())
print("no account at a financial institution (account_fin=0):",
      (asked & (df.account_fin == 0)).sum(), "of", (df.account_fin == 0).sum())
print("asked although account_fin=1:", (asked & (df.account_fin == 1)).sum())

section("7. Segment sizes (n)")
age = pd.cut(df["age"], [14, 24, 34, 49, 120], labels=["15-24", "25-34", "35-49", "50+"])
print("age band:", age.value_counts().sort_index().to_dict())
print("income: bottom 40%:", (df.inc_q <= 2).sum(), "| top 60%:", (df.inc_q >= 3).sum())
print("education (1 primary or less, 2 secondary, 3 tertiary, 4 dk):", df["educ"].value_counts().sort_index().to_dict())
print("female x urbanicity:")
print(pd.crosstab(lab["female"], lab["urbanicity_f2f"]))
