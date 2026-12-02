# Who in Bangladesh still has no account, and why?

A microfinance or mobile money company planning a new savings product needs to know who it would be for. I used
the World Bank's Global Findex survey for Bangladesh to see which adults still have no account, who relies on
mobile money alone, and what reasons people give for staying out.

I used Python, PostgreSQL, Excel and Power BI.

![Power BI overview](images/pbi_1_overview.png)

## The question

I framed it as a request from the Head of Product at an MFI or MFS company:

- How many adults have no account, and how many use only mobile money?
- Which groups are furthest behind: women, rural adults, poorer adults, the young, the less educated?
- What reasons do people give for not having an account?
- How do people without an account save and borrow today, and can a phone reach them?

## What I found

**Almost half of adults have no account.** 52.8% have one (95% interval 49.3% to 56.3%), which matches the
published Findex figure of 53%. 37.7% have an account at a bank or other financial institution and 15.1% have
mobile money only. 47.2% have neither.

**Women are the largest group left out.** 43.5% of women have an account, against 62.9% of men, a gap of
19.4 points (95% interval 12.5 to 26.3). Women make up 62.1% of the adults with no account, although they are
51.8% of all adults. Of the six gaps I tested, this is the largest.

**The gender gap is widest among people who work.** Among adults in the workforce, 41.6% of women have an
account against 67.7% of men, a gap of 26.1 points. Out of the workforce the gap is 7.5 points and not clearly
above zero. Working goes with a higher rate for men (67.7% against 51.6%), but not for women (41.6% against
44.0%). The groups are small (138 working women), so the pattern is clear but its exact size is not.

**Lack of money comes first, distrust comes low.** Of the 620 people with no account at a financial
institution, 78.2% say they do not have enough money and 47.9% say accounts are too expensive. Lack of trust is
20.7% overall, but 24.6% among people with no account at all against 9.1% among mobile money users.

**Most people without an account have a phone, but few save.** Among adults with no account, 68.8% own a
mobile phone, yet only 13.0% saved in the past year and 3.4% saved in an informal savings club. 61.9% of women
with no account own a phone. Mobile money users saved more often (25.3%).

**Some differences I expected are not clear in this data.** The gaps by income (6.9 points), age (6.7) and
area (3.7) all have intervals that include zero. Income does not rise in a straight line: the richest fifth
(47.4%) is below the fourth (61.3%), which may be noise.

## What I would suggest

1. Build the first version of the product for women, and in particular women in work. They are the group
   furthest from an account.
2. Remove the reasons people give: no minimum balance and no fees on small deposits, since lack of money and
   cost are named far more often than anything else.
3. Reach people through the phone. More than two in three adults without an account already own one, and
   mobile money users name distrust far less often.
4. Offer a savings feature to the 15.1% who have mobile money only. They already use an account and save more
   often than people with none.
5. Do not size rural or low-income targets from this survey alone. Check them against a larger source first,
   and try the product with a small group before a full launch.

## Data and its limits

Source: Global Financial Inclusion (Global Findex) Database 2021, Bangladesh. World Bank Microdata Library,
catalog 4615, reference ID `BGD_2021_FINDEX_v02_M`, DOI [10.48529/qda7-6z97](https://doi.org/10.48529/qda7-6z97).
Citation: Demirgüç-Kunt, A., Klapper, L., Singer, D. and Ansar, S. (2022), *The Global Findex Database 2021*.
World Bank. Downloaded on 2 December 2026.

- 1,000 adults aged 15 and over, interviewed face to face from 27 February to 30 March 2022.
- The data is a "Public Use" file. Its terms do not allow the microdata to be shared, so the survey file, the
  cleaned respondent table and anything with one row per person stay out of this repository. Only weighted
  results by group are published here.
- Every share is weighted with the survey weight. The file has no strata or cluster columns, so I built the
  intervals from the effective sample size (786.9 of 1,000). They are approximate and probably a little too
  narrow.
- Only 24% of the weighted sample is rural, which looks low for Bangladesh. I could not find out why, so rural
  results need care.
- One survey round, early 2022. It shows differences between groups, not what causes them.
- There is no district or division, no provider, no balance and no price, so the data cannot size demand for a
  product.

## Cleaning

No rows were removed. I turned the survey's 1/2 codes into 0/1 flags, set "don't know" and "refused" answers to
missing rather than "no", and merged the 13 people with tertiary education into "secondary or more". The
question about reasons was also put to 120 people who do have an account at a financial institution; I could
not explain why, so I left their answers out. Every decision, with the reason and the number of rows affected,
is in [decision_log.md](decision_log.md).

## How it was built

| Step | Where |
|---|---|
| Profile and clean the survey file | `scripts/01_profile.py`, `02_clean.py` |
| SQL: weighted shares by group with `SUM(wgt * flag) / SUM(wgt)`, gaps ranked with `RANK()`, reasons and usage unpivoted with `CROSS JOIN LATERAL` | `sql/`, `scripts/03_load_db.py`, `04_run_queries.py` |
| Analysis: intervals, two-proportion z-tests, a chi-square check, gaps within groups | `notebooks/analysis.ipynb` |
| Excel segment profile: compare any two groups with `XLOOKUP`, a gap table with p-values, rough sizing of a target group | `excel/Inclusion_Segment_Profile.xlsx` |
| Power BI report, four pages | `powerbi/N2_Inclusion.pbip` |

A group with fewer than 30 people gets no share anywhere in the project. With six main comparisons, I count a
gap as clear only when p is below 0.0083 (0.05 divided by 6). I checked the SQL, the Excel workbook and all 16
Power BI measures against pandas; in Power BI, 97 of 97 values matched.

## Dashboard

| | |
|---|---|
| ![Overview](images/pbi_1_overview.png) | ![Gender and income gap](images/pbi_2_gender_income.png) |
| ![Barriers](images/pbi_3_barriers.png) | ![Savings and phone access](images/pbi_4_savings.png) |

The Excel segment profile:

![Excel segment profile](images/excel_segment.png)

## Run it yourself

1. Register on the [World Bank Microdata Library](https://microdata.worldbank.org/catalog/4615), accept the terms
   and download the Stata version. Put `micro_bgd.dta` in `data/raw/`.
2. Set up Python:

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

python scripts/01_profile.py
python scripts/02_clean.py
```

3. For the SQL steps, create an empty PostgreSQL database called `findex_db`. The scripts connect as `postgres`
   on localhost and take the password from `pgpass.conf`.

```
python scripts/03_load_db.py
python scripts/04_run_queries.py
python scripts/05_build_excel.py
python scripts/06_export_powerbi.py
```

4. Run `notebooks/analysis.ipynb`.
5. Open `powerbi/N2_Inclusion.pbip`, point the three data paths in Transform data to your own `powerbi/data`
   folder and refresh. Details are in [powerbi/layout_spec.md](powerbi/layout_spec.md).
