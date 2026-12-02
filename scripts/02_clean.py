"""Clean the Findex 2021 Bangladesh file into one tidy respondent table.

Run: python scripts/02_clean.py
Writes data/processed/clean_respondents.csv (gitignored, one row per respondent).
Every decision is explained in decision_log.md.
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "micro_bgd.dta"
OUT = ROOT / "data" / "processed" / "clean_respondents.csv"

df = pd.read_stata(RAW, convert_categoricals=False)


def yes_no(s):
    """1 yes -> 1, 2 no -> 0, anything else (dk, refused, not asked) -> missing."""
    return s.map({1: 1.0, 2: 0.0})


out = pd.DataFrame({"respondent_id": df["wpid_random"], "wgt": df["wgt"]})

# who they are
out["is_female"] = (df["female"] == 1).astype(int)  # raw: 1 female, 2 male
out["age"] = df["age"].astype(int)
out["age_band"] = pd.cut(df["age"], [14, 24, 34, 49, 120], labels=["15-24", "25-34", "35-49", "50+"]).astype(str)
out["education"] = df["educ"].map({1: "primary or less", 2: "secondary or more", 3: "secondary or more"})  # 3 = 13 rows
out["income_quintile"] = df["inc_q"].astype(int)
out["poorest_40"] = (df["inc_q"] <= 2).astype(int)
out["is_rural"] = (df["urbanicity_f2f"] == 1).astype(int)  # raw: 1 rural, 2 urban
out["in_workforce"] = (df["emp_in"] == 1).astype(int)
out["owns_mobile"] = (df["mobileowner"] == 1).astype(int)
out["has_internet"] = yes_no(df["internetaccess"])

# accounts
out["account"] = df["account"].astype(int)
out["account_fin"] = df["account_fin"].astype(int)
out["account_mob"] = df["account_mob"].astype(int)
out["account_type"] = np.select(
    [df["account_fin"] == 1, df["account_mob"] == 1],
    ["financial institution", "mobile money only"],
    default="no account",
)

# saving, borrowing, digital payments
out["saved"] = df["saved"].astype(int)
out["saved_fin_inst"] = yes_no(df["fin17a"])
out["saved_informal_club"] = yes_no(df["fin17b"])
out["borrowed"] = df["borrowed"].astype(int)
out["borrowed_fin_inst"] = yes_no(df["fin22a"])
out["borrowed_family_friends"] = yes_no(df["fin22b"])
out["any_digital_payment"] = df["anydigpayment"].astype(int)
out["merchant_digital_payment"] = df["merchantpay_dig"].astype(int)

# reasons for no account: only kept for people without an account at a financial institution
reasons = {"a": "far", "b": "expensive", "c": "documents", "d": "trust",
           "e": "religion", "f": "lack_money", "g": "family_has", "h": "no_need"}
for letter, name in reasons.items():
    out[f"reason_{name}"] = yes_no(df[f"fin11{letter}"]).where(df["account_fin"] == 0)

# checks
assert len(out) == 1000
assert out["respondent_id"].is_unique
assert (out["wgt"] > 0).all()
flags = [c for c in out if c.startswith(("reason_", "saved", "borrowed", "account", "is_", "any_", "merchant_",
                                         "owns_", "has_", "in_workforce", "poorest"))]
flags = [c for c in flags if c != "account_type"]
for c in flags:
    assert set(out[c].dropna().unique()) <= {0, 1}, c
assert out["account_type"].value_counts().sum() == 1000

# what changed, for the decision log
print("rows:", len(out), "columns:", out.shape[1])
print("account_type:", out["account_type"].value_counts().to_dict())
print("education:", out["education"].value_counts(dropna=False).to_dict())
for c in ["has_internet", "saved_fin_inst", "saved_informal_club"]:
    print(f"{c}: missing {out[c].isna().sum()}")
asked = df["fin11a"].notna()
print("reason columns: asked", asked.sum(), "| kept (account_fin=0)", out["reason_far"].notna().sum(),
      "| blanked although asked (account_fin=1)", (asked & (df["account_fin"] == 1)).sum())
for c in [c for c in out if c.startswith("reason_")]:
    print(f"{c}: yes {int((out[c] == 1).sum())}, no {int((out[c] == 0).sum())}, missing among kept "
          f"{int(out.loc[df['account_fin'] == 0, c].isna().sum())}")

OUT.parent.mkdir(parents=True, exist_ok=True)
out.to_csv(OUT, index=False)
print("saved", OUT.name)
