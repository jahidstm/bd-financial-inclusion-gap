# Decision log

Source: Global Findex Database 2021, Bangladesh. World Bank Microdata Library, reference ID
`BGD_2021_FINDEX_v02_M`, catalog 4615, https://microdata.worldbank.org/catalog/4615,
DOI [10.48529/qda7-6z97](https://doi.org/10.48529/qda7-6z97).
Citation: Demirguc-Kunt, Klapper, Singer and Ansar (2022), The Global Findex Database 2021.
File used: `micro_bgd.dta`, downloaded 2 December 2026. 1,000 respondents, 114 variables, fieldwork
27 February to 30 March 2022, face-to-face.

## Access terms

The data was requested through "Application for Access to a Public Use Dataset". The terms I accepted say:

- The data is used only by the person who applied. It is not redistributed or sold without the Microdata
  Library's prior written agreement.
- It is used for statistical and scientific research, to produce aggregated information, not to look into
  specific people or organisations.
- No attempt is made to identify respondents, or to link the data with other data that could identify them.
- Any publication cites the source.

What this means for the repo: the `.dta` file, the cleaned respondent table and anything with one row per
respondent stay on my computer (all are gitignored). Only aggregates are published (weighted shares, gaps,
confidence intervals, test results). This is what the plan already assumed, so no rule changed.

## Issues found in the profile (`scripts/01_profile.py`)

All counts come from the script output.

1. **No survey design columns.** There is a weight (`wgt`) but no strata, cluster or region column. Weights
   sum to 1,000 (mean 1.0, range 0.368 to 2.516). The Kish effective sample size is 786.9 of 1,000. Intervals
   built from it allow for the weights but not for clustering, so they are probably somewhat too narrow.
2. **Rural share looks high.** 260 respondents are rural and 740 urban (24.0% rural after weighting). I have
   not compared this with the national urban share, and I could not find an explanation in the Bangladesh
   sampling notes. I use the variable as given and say so in the write-up.
3. **Weights look right.** The weighted account share is 52.8%, against the published 53% (difference
   -0.2 points). Unweighted, 58.8% of respondents are women; weighted, 51.8%. So the weights matter and
   every share must use them.
4. **Odd codes.** `female` is 1 female / 2 male, and `urbanicity_f2f` is 1 rural / 2 urban (the variable
   label only says "lives in rural area"). Neither is 0/1.
5. **Education has a tiny top group.** 441 primary or less, 545 secondary, 13 tertiary, 1 "don't know".
6. **Reasons for having no account (`fin11a` to `fin11h`) were asked of 740 people.** These are all 620 people
   without an account at a financial institution (471 with no account at all and 149 with only a mobile money
   account), plus 120 people who do have an account at a financial institution. I could not find out why the
   120 were asked. The documentation PDF is not in `data/raw`.
7. **"Don't know" answers.** Among the 620 asked, "don't know" is 53 for "too expensive", 23 for "religious
   reasons", 20 for "no need", 15 for "too far", 14 for "lack trust", 13 for "lack documentation",
   4 for "family member has one" and 3 for "lack money". Elsewhere: 5 on internet access, 1 on education,
   1 on saving at a financial institution, 4 on saving in an informal club.
8. **Account definition is consistent.** `account` equals "account at a financial institution or mobile money
   account" in all 1,000 rows. 380 have a financial institution account, 149 mobile money only, 471 neither.
9. **Unused columns.** `fin14_2_China`, `fin14c_2_China`, `fin31b1_China` and `fin45_1_China` are empty in
   all rows. `economy`, `economycode` and `fin43e` have a single value.
10. **Small groups.** 13 with tertiary education, 21 who made a digital merchant payment, 56 who saved at a
    financial institution. Segment sizes that are fine: age bands 230, 264, 268, 238; poorest 40% 394;
    women x rural 153, women x urban 435, men x rural 107, men x urban 305.
11. **One result to watch.** Weighted account share by income quintile is 44.4, 52.8, 58.0, 61.3 and 47.4%.
    The richest fifth is below the fourth. With about 190 people per quintile this may be noise. I have not
    tested it yet (Phase 3).

## Decisions (`scripts/02_clean.py`)

| # | Decision | Why | Rows affected | Alternative |
|---|---|---|---|---|
| 1 | Keep all 1,000 rows | No duplicates (respondent id is unique), weights all positive | 0 removed | none needed |
| 2 | Recode `female`, rural and workforce to 0/1 flags (`is_female`, `is_rural`, `in_workforce`) | The raw 1/2 codes are easy to misread | 1,000 | keep raw codes |
| 3 | Merge tertiary into "secondary or more" (558); "don't know" becomes missing | 13 people is too few to report alone | 13 merged, 1 missing | drop education |
| 4 | Age bands 15-24, 25-34, 35-49, 50+ | Each band has 230 or more people | 1,000 | single years |
| 5 | `poorest_40` = income quintiles 1 and 2 | 394 people; matches the usual "poorest 40%" cut | 1,000 | keep quintiles only |
| 6 | `account_type`: financial institution (380), mobile money only (149), no account (471) | Mutually exclusive, adds to 1,000. "Mobile money only" means no account at a financial institution but a mobile money account | 1,000 | overlapping flags |
| 7 | "Don't know" and "refused" become missing, never 0 | Treating them as "no" would bias shares | see issue 7 | count as "no" |
| 8 | Keep the reason columns only for the 620 people with no account at a financial institution; blank them for the 120 who have one | The reason is meaningless for someone with an account, and I cannot explain why they were asked | 120 blanked | keep all 740 |
| 9 | Use 29 of the 114 columns (demographics, account flags, saving, borrowing, digital payment, mobile and internet, the 8 reasons). The clean table has 32 columns because 3 are derived (`age_band`, `poorest_40`, `account_type`) | The rest are not needed for the question | 85 not used | keep everything |
| 10 | Use `wgt` as given, do not rescale | It already has mean 1.0 and reproduces the published 52.8 vs 53% | 0 | rescale to population |
| 11 | Report intervals from the Kish effective sample size, labelled as approximate | No strata or cluster columns exist (issue 1) | n/a | bootstrap |
| 12 | Segments with fewer than 30 respondents are shown as "too few" | Shares from so few people are not reliable | applies to tertiary (13) and digital merchant payment (21) | show with a warning |

Checks in the script: 1,000 rows, unique id, positive weights, all flags only 0, 1 or missing, account types
add to 1,000. After cleaning, weighted account shares match the raw file: 52.8% overall, 43.5% women,
62.9% men, 50.0% rural, 53.7% urban.

## Notes from the SQL step (`sql/`, `scripts/04_run_queries.py`)

- **Digital payment is tied to having an account.** `any_digital_payment` is 1 for all 149 mobile-money-only
  people, for 302 of 380 people with a financial institution account, and for none of the 471 people with no
  account. So "uses digital payments" mostly repeats "has an account", and I will not present it as a separate
  finding.
- **9 people with no account say they saved at a financial institution** (1.9% weighted). I cannot explain
  this from the file. They stay in as they are, and I will not draw conclusions from that cell.
- **Barrier shares use the people who answered.** "Don't know" is left out of the denominator, so the share
  can differ slightly from one that counts everyone asked (for example "too expensive": 567 answered of 620).
- **Outputs.** `data/processed/sql_*.csv` hold weighted shares, gaps and counts only, with no respondent rows.
  The script asserts this, and that any group under 30 respondents shows no share.
- **Cross-check.** Women with an account 43.5% and "lack money" among people with no financial institution
  account 78.2% match pandas on the clean file (within 0.05).

## Notes from the Excel step (`scripts/05_build_excel.py`)

- `sql/02_gaps.sql` now also returns the effective sample size of each group and a sixth pair (out of
  workforce vs in workforce), so the Excel gap table can compute intervals and p-values itself and match the
  notebook. The outputs in `data/processed/sql_02_gaps.csv` were regenerated.
- Two workbooks come from one script. The committed `Inclusion_Segment_Profile.xlsx` holds weighted
  aggregates only. The local `_full.xlsx` also holds the respondent columns it needs and computes the same
  numbers by formula (gitignored).
- Checked in Excel: no error cells in either workbook. The full workbook reproduces the notebook's gaps,
  intervals and p-values (for example rural vs urban p = 0.358, Q4 vs Q5 p = 0.012). The committed workbook
  differs by at most a few thousandths in p (0.359) and a few units in counts, because its inputs are rounded
  to 0.1.
- The target sizing sheet takes an example population (100,000) that the user replaces. It is an input, not
  a finding.
