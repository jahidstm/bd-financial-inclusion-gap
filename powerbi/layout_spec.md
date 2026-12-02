# Power BI report: layout spec

Open `powerbi/N2_Inclusion.pbip` (Power BI Project format, so the report is stored as text files) and press
Refresh.

The model reads the CSV files written by `scripts/06_export_powerbi.py` into `powerbi/data/`. They are not
in the repository, because `fact_respondent` has one row per survey respondent and the survey terms do not
allow the microdata to be shared. The data source paths in Power Query are absolute: on another computer,
change them in Transform data -> Advanced editor, then Refresh.

Do not use "Publish to web": it would share the underlying respondent table. Screenshots go in the README.

## Model

| Table | Rows | One row per | Key |
|---|---|---|---|
| fact_respondent | 1,000 | respondent | respondent_id |
| fact_reasons | 4,815 | respondent and reason (only people with no financial institution account, "don't know" left out) | |
| fact_usage | 6,990 | respondent and saving, borrowing or phone question ("don't know" left out) | |

Relationships (many to one, single direction):
`fact_respondent[respondent_id]` -> `fact_reasons[respondent_id]` and
`fact_respondent[respondent_id]` -> `fact_usage[respondent_id]`.
Slicers on `fact_respondent` therefore filter all three tables. `wgt` is repeated in the two long tables so
the measures do not need `RELATED`.

After loading, check in Power Query: `wgt` is **Decimal number**, `respondent_id` and the `has_*`, `said_yes`
and `flag` columns are **Whole number**.

Every share is weighted with `wgt` and is blank for a selection with fewer than 30 respondents (or 30
answers). The 95% interval is a Wilson interval on the effective sample size, so it is approximate
(see `decision_log.md`). One respondent has no education answer and shows as "Not stated".

## Formats

| Measures | Format |
|---|---|
| % Any Account, % Financial Institution, % Mobile Money Only, % No Account, Any Account Low, Any Account High, % Gave Reason, % Yes | Percentage, 1 decimal |
| Gender Gap, Gap vs All Adults | Decimal, 1 place (percentage points) |
| Effective n | Decimal, 1 place |
| Respondents, Answers, People Asked, Usage Answers | Whole number |

## Check values (from `scripts/06_export_powerbi.py`, no slicer selected)

| Measure | Value |
|---|---|
| Respondents / Effective n | 1,000 / 786.9 |
| % Any Account (Low, High) | 52.8% (49.3%, 56.3%) |
| % Financial Institution / % Mobile Money Only / % No Account | 37.7% / 15.1% / 47.2% |
| % Any Account: Women / Men (Gender Gap) | 43.5% (n 588) / 62.9% (n 412) (19.4) |
| % Any Account by income fifth, Q1 to Q5 | 44.4 / 52.8 / 58.0 / 61.3 / 47.4 |
| Workforce: women / men | in 41.6 / 67.7, out 44.0 / 51.6 |
| People Asked | 620 |
| % Gave Reason, top four | Lack money 78.2, Too expensive 47.9, Too far 32.3, Lack documents 29.0 |
| Saved in the past year: no account / mobile money only / financial institution | 13.0 / 25.3 / 35.6 |
| Owns a mobile phone: no account / mobile money only / financial institution | 68.8 / 84.8 / 89.3 |

## Pages

The plan named a fourth page "Digital Payments". It is replaced by "Savings and Phone Access", because
`any_digital_payment` is 1 for every mobile money user and 0 for everyone without an account, so it
mostly repeats account ownership (see `decision_log.md`).

| Page | Question | Visuals |
|---|---|---|
| Inclusion Overview | How many adults are outside, and who uses only mobile money? | Headline card, 5 cards, three 100% stacked bars (by gender, area, age band) |
| Gender and Income Gap | Where is the gap largest, and is it more than noise? | Gender Gap card, column chart by income fifth and gender, column chart by workforce and gender, table with n and interval |
| Barriers | Why do people have no account? | People Asked card, bar chart of reasons sorted high to low, table with answers |
| Savings and Phone Access | How do people without an account save, borrow and use phones today? | Clustered bar of measures by account type, matrix of the same numbers |

Slicers on every page, one row under the title: Gender, Area, Income group, Age band, Education, Workforce
(fewer on pages 3 and 4 where they would leave too few people). On the Barriers page the account type
slicer only makes sense for "No account" and "Mobile money only": "Financial institution" leaves it empty.

## Style

Account type: financial institution blue `#2A78D6`, mobile money only aqua `#00B894`, no account orange
`#EB6834`. Gender: women purple `#7B4FBF`, men green `#2E9E6B`. Single measures use blue. Both pairs were
checked with the palette validator (colour-blind separation and contrast).

Theme: `powerbi/theme_n2.json` (View -> Themes -> Browse for themes). Canvas 1280 x 720. Every page has a
navy side bar (`#1F2A44`, 200 px wide) with the report title, a vertical page navigator and a "Clear all
slicers" button, as in the garment and export reports. Do not use pie charts or two y-axes.

## Checks done

All 16 measures were compared with pandas on the same CSV files through the local Power BI engine: 97 of 97
values match (overall shares and interval, gender, income fifth, workforce by gender with intervals, reasons,
trust by account type, and the saving and phone measures by account type).
