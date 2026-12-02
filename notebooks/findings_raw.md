# Raw findings (not final wording)

Every number below is printed by `notebooks/analysis.ipynb` or saved by `scripts/04_run_queries.py`.
Data: Global Findex 2021, Bangladesh, 1,000 adults, February to March 2022. All shares are weighted.
Intervals are 95%, built on the Kish effective sample size (786.9 of 1,000, design effect 1.27). The file
has no strata or cluster columns, so the intervals are approximate and probably a little too narrow.

Strength labels: **strong** (clear gap, p below 0.0083, the Bonferroni level for the six main tests),
**moderate** (clear but on smaller groups, or p between 0.0083 and 0.05), **weak** (p above 0.05 or interval
crosses zero), **uncertain** (depends on a questionable variable or on picking the lowest of many groups).
All of these are differences between groups. None of them shows a cause.

## 1. Almost half of adults have no account

- Any account 52.8% [49.3, 56.3]: 37.7% at a financial institution, 15.1% mobile money only.
  No account 47.2% [43.7, 50.7].
- The 52.8% matches the published Findex figure for Bangladesh (53%).
- **Strong.**

## 2. Women are the largest group left out

- Women 43.5% with an account, men 62.9%: a gap of 19.4 points [12.5, 26.3], p < 0.001. It is the largest
  of the six gaps tested. 56.5% of women have no account.
- Women are 62.1% of adults with no account, against 51.8% of all adults.
- At a financial institution the gap is 14.8 points [8.0, 21.5].
- **Strong.**

## 3. The gender gap is widest among people who work

- In the workforce: women 41.6%, men 67.7%, gap 26.1 points [15.0, 37.2], p < 0.001.
- Out of the workforce: women 44.0%, men 51.6%, gap 7.5 points [-3.3, 18.4], p = 0.17.
- So working goes with a higher ownership rate for men (67.7% vs 51.6%) but not for women (41.6% vs 44.0%).
- The gap stays at about 18 to 24 points inside each income and area group (poorest 40% 19.6, richer 60%
  19.1, rural 23.2, urban 18.2) and among people with secondary education or more (23.7). It is smaller
  among people with primary education or less (11.6, p = 0.034).
- **Moderate.** The pattern is clear, but the groups of working women (138) and non-working men (129) are
  small.

## 4. Schooling and work matter; income, age and area matter less

- Primary or less vs secondary or more: 46.6% vs 56.6%, gap 10.1 [3.1, 17.0], p = 0.005. **Strong.**
- Out of vs in the workforce: 46.1% vs 60.7%, gap 14.6 [7.6, 21.5], p < 0.001. **Strong**, but it overlaps
  with gender: 450 of the 588 women are out of the workforce, against 129 of the 412 men.
- Poorest 40% vs richer 60%: gap 6.9 [-0.2, 14.1], p = 0.057. **Weak.**
- Age 15-24 vs 25 and over: gap 6.7 [-1.4, 14.9], p = 0.10. **Weak.**
- Rural vs urban: gap 3.7 [-4.2, 11.6], p = 0.36. **Weak.**

## 5. Mobile money hides a rural gap in bank-type accounts

- Rural adults: 30.1% financial institution account and 19.9% mobile money only. Urban: 40.1% and 13.6%.
- Financial institution gap, rural vs urban: 10.0 points [2.6, 17.4], p = 0.008. For any account it is only
  3.7 points.
- **Uncertain.** Only 24.0% of the weighted sample is rural, which looks low (see decision log), so the rural
  figures may not represent rural Bangladesh well.

## 6. Income does not rise in a straight line

- Share with an account by income fifth: 44.4%, 52.8%, 58.0%, 61.3%, then 47.4% for the richest fifth.
- Unweighted chi-square across the five groups: 9.30, df 4, p = 0.054.
- Fourth vs richest fifth: 61.3% vs 47.4%, p = 0.012. Poorest vs fourth: 44.4% vs 61.3%, p = 0.002.
- **Uncertain.** The drop at the top is not clear once several comparisons are allowed for, and income
  fifths here are within Bangladesh, from a single question.

## 7. Lack of money is the main reason; cost comes second

- Among the 620 people with no account at a financial institution (more than one reason allowed):
  lack money 78.2% [74.3, 81.6], too expensive 47.9% [43.3, 52.5], too far 32.3%, lack documents 29.0%,
  no need 28.6%, family member has one 22.6%, lack trust 20.7%, religious reasons 8.4%.
- **Strong** for the order at the top: lack of money is far ahead of every other reason, and cost is clearly
  second.
- Lack of trust: 24.6% of people with no account at all, against 9.1% of mobile-money-only users, gap 15.4
  points [8.6, 22.2], p < 0.001. **Moderate.** The data cannot say whether using mobile money builds trust or
  whether more trusting people take it up.
- Other reasons do not differ clearly between those two groups (all p > 0.05).

## 8. People with no account rarely save, but most have a phone

- People with no account: 13.0% saved in the past year, 3.4% in an informal savings club, 26.2% borrowed
  from family or friends, 68.8% own a mobile phone, 18.1% have internet access.
- Mobile money only: 25.3% saved in the past year (p = 0.0045 against no account), 84.8% own a phone.
- Women with no account (318 people): 61.9% own a mobile phone.
- **Moderate.** It describes the starting point for a savings product, not demand for one.
- Note: 9 people with no account say they saved at a financial institution (1.9%). I cannot explain this.

## 9. Lowest-ownership groups (two traits combined)

- 80 combinations, all with at least 30 people. Lowest: age 15-24 with primary education or less 34.7%
  (n = 39, [20.9, 51.7]); women 50+ 35.5% (n = 106); women 15-24 36.3% (n = 144); age 15-24 out of the
  workforce 36.9% (n = 140); rural poorest 40% 37.0% (n = 123); women in the poorest 40% 39.4% (n = 235).
- Highest: men aged 25-34 71.3% (n = 90), men with secondary education or more 68.5%, men in the workforce
  67.7%.
- **Uncertain** as a ranking. The lowest of 80 groups is low partly by chance, and the intervals overlap.
  What holds up is the pattern: women appear in most of the lowest groups and men in all of the highest.

## What the data cannot answer

- Why any gap exists, or what would close it.
- Change over time: this is one survey round, early 2022.
- Location below rural/urban: no division or district.
- Which provider people use, how much they hold, or what they would pay for a savings product.
- How wide the intervals really are, without the strata and cluster design.
- Whether the rural share of the sample is right (24% weighted).
