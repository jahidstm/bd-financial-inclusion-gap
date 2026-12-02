# Write the Power BI model tables to powerbi/data/ (gitignored: fact_respondent has one row per respondent)
# and print the values the report should show.
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data" / "processed", ROOT / "powerbi" / "data"
OUT.mkdir(parents=True, exist_ok=True)
c = pd.read_csv(DATA / "clean_respondents.csv")

# display labels for the report
c["gender"] = c.is_female.map({1: "Women", 0: "Men"})
c["area"] = c.is_rural.map({1: "Rural", 0: "Urban"})
c["income_group"] = c.poorest_40.map({1: "Poorest 40%", 0: "Richer 60%"})
c["income_quintile_label"] = c.income_quintile.map({1: "Q1 poorest", 2: "Q2", 3: "Q3", 4: "Q4", 5: "Q5 richest"})
c["education_label"] = c.education.fillna("not stated").str.capitalize()  # 1 respondent
c["workforce"] = c.in_workforce.map({1: "In workforce", 0: "Out of workforce"})
c["account_type_label"] = c.account_type.str.capitalize()

fact_respondent = pd.DataFrame({
    "respondent_id": c.respondent_id, "wgt": c.wgt, "gender": c.gender, "area": c.area,
    "income_group": c.income_group, "income_quintile": c.income_quintile_label, "age_band": c.age_band,
    "education": c.education_label, "workforce": c.workforce, "account_type": c.account_type_label,
    "has_account": c.account, "has_fin_inst": (c.account_type == "financial institution").astype(int),
    "has_mobile_only": (c.account_type == "mobile money only").astype(int),
    "has_no_account": (c.account_type == "no account").astype(int),
})

# reasons and usage: one row per respondent and item, "don't know" rows left out (same as the SQL files)
REASONS = {"reason_far": "too far", "reason_expensive": "too expensive", "reason_documents": "lack documents",
           "reason_trust": "lack trust", "reason_religion": "religious reasons", "reason_lack_money": "lack money",
           "reason_family_has": "family member has one", "reason_no_need": "no need"}
USAGE = {"saved": "saved in the past year", "saved_informal_club": "saved in an informal savings club",
         "saved_fin_inst": "saved at a financial institution", "borrowed_family_friends": "borrowed from family or friends",
         "borrowed_fin_inst": "borrowed from a financial institution", "owns_mobile": "owns a mobile phone",
         "has_internet": "has internet access"}


def long_table(columns, item_name, flag_name):
    t = c[["respondent_id", "wgt"] + list(columns)].melt(["respondent_id", "wgt"], var_name=item_name, value_name=flag_name)
    t[item_name] = t[item_name].map(columns).str.capitalize()
    return t.dropna(subset=[flag_name]).astype({flag_name: int}).reset_index(drop=True)


fact_reasons = long_table(REASONS, "reason", "said_yes")
fact_usage = long_table(USAGE, "metric", "flag")

# the long tables must match the SQL results
sql_bar = pd.read_csv(DATA / "sql_03_barriers.csv").query("grp == 'no account at a financial institution'")
assert (fact_reasons.groupby("reason").size().rename(index=str.lower).sort_index() == sql_bar.set_index("reason").n_answered.sort_index()).all()
sql_use = pd.read_csv(DATA / "sql_04_usage.csv").query("grp == 'all adults'")
mine = fact_usage.groupby("metric").size().rename(index=str.lower)  # 7 of the 9 SQL metrics (no digital payment)
assert (mine == sql_use.set_index("metric").n_answered.reindex(mine.index)).all()
assert fact_reasons.respondent_id.nunique() == 620 == (c.account_fin == 0).sum()
assert fact_respondent.respondent_id.is_unique and fact_reasons.respondent_id.isin(c.respondent_id).all()

for name, df in {"fact_respondent": fact_respondent, "fact_reasons": fact_reasons, "fact_usage": fact_usage}.items():
    df.to_csv(OUT / f"{name}.csv", index=False)
    print(f"{name}.csv: {len(df)} rows")


# values the report must show (no slicer selected unless stated)
def share(d, col):
    return 100 * (d.wgt * d[col]).sum() / d.wgt.sum()


def wilson(d, col):
    ne, p = d.wgt.sum() ** 2 / (d.wgt ** 2).sum(), share(d, col) / 100
    mid, half = (p + 1.96 ** 2 / (2 * ne)) / (1 + 1.96 ** 2 / ne), 1.96 * np.sqrt(p * (1 - p) / ne + 1.96 ** 2 / (4 * ne ** 2)) / (1 + 1.96 ** 2 / ne)
    return ne, 100 * (mid - half), 100 * (mid + half)


f = fact_respondent
ne, lo, hi = wilson(f, "has_account")
print("\nexpected values")
print(f"n {len(f)} | effective n {ne:.1f} | any account {share(f, 'has_account'):.1f} [{lo:.1f}, {hi:.1f}] | "
      f"financial institution {share(f, 'has_fin_inst'):.1f} | mobile only {share(f, 'has_mobile_only'):.1f} | "
      f"no account {share(f, 'has_no_account'):.1f}")
women, men = f[f.gender == "Women"], f[f.gender == "Men"]
print(f"women {share(women, 'has_account'):.1f} (n {len(women)}) | men {share(men, 'has_account'):.1f} (n {len(men)}) | "
      f"gap {share(men, 'has_account') - share(women, 'has_account'):.1f}")
print("income quintiles:", {q: round(share(d, "has_account"), 1) for q, d in f.groupby("income_quintile")})
for wf, d in f.groupby("workforce"):
    print(f"{wf}: women {share(d[d.gender == 'Women'], 'has_account'):.1f}, men {share(d[d.gender == 'Men'], 'has_account'):.1f}")
rs = fact_reasons.groupby("reason").apply(lambda d: 100 * (d.wgt * d.said_yes).sum() / d.wgt.sum(), include_groups=False)
print("reasons (% yes):", rs.sort_values(ascending=False).round(1).to_dict())
u = fact_usage.merge(f[["respondent_id", "account_type"]], on="respondent_id")
for t in ["No account", "Mobile money only", "Financial institution"]:
    d = u[u.account_type == t]
    print(t, {m: round(100 * (g.wgt * g.flag).sum() / g.wgt.sum(), 1) for m, g in d.groupby("metric")
              if m in ("Saved in the past year", "Saved in an informal savings club", "Owns a mobile phone")})
