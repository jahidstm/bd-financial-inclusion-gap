-- How large is the account gap between pairs of groups, and which gap is biggest?
-- Group a is the first-named group. gap = group b minus group a, in percentage points,
-- so a positive gap means group a is behind. Weighted with wgt. n_eff is the Kish effective sample size.
WITH people AS (
    SELECT 'women vs men' AS pair, CASE WHEN is_female = 1 THEN 'a' ELSE 'b' END AS side, wgt, account, account_fin
    FROM respondents
    UNION ALL
    SELECT 'rural vs urban', CASE WHEN is_rural = 1 THEN 'a' ELSE 'b' END, wgt, account, account_fin
    FROM respondents
    UNION ALL
    SELECT 'poorest 40% vs richer 60%', CASE WHEN poorest_40 = 1 THEN 'a' ELSE 'b' END, wgt, account, account_fin
    FROM respondents
    UNION ALL
    SELECT 'age 15-24 vs 25 and over', CASE WHEN age_band = '15-24' THEN 'a' ELSE 'b' END, wgt, account, account_fin
    FROM respondents
    UNION ALL
    SELECT 'primary or less vs secondary or more',
           CASE WHEN education = 'primary or less' THEN 'a' ELSE 'b' END, wgt, account, account_fin
    FROM respondents WHERE education IS NOT NULL
    UNION ALL
    SELECT 'out of workforce vs in workforce', CASE WHEN in_workforce = 0 THEN 'a' ELSE 'b' END, wgt, account, account_fin
    FROM respondents
),
rates AS (
    SELECT pair, side, COUNT(*) AS n,
           SUM(wgt) ^ 2 / SUM(wgt ^ 2) AS n_eff,
           100 * SUM(wgt * account) / SUM(wgt) AS pct_account,
           100 * SUM(wgt * account_fin) / SUM(wgt) AS pct_fin_inst
    FROM people
    GROUP BY pair, side
)
SELECT a.pair, a.n AS n_a, b.n AS n_b,
       ROUND(a.n_eff::numeric, 1) AS n_eff_a, ROUND(b.n_eff::numeric, 1) AS n_eff_b,
       ROUND(a.pct_account::numeric, 1) AS pct_account_a,
       ROUND(b.pct_account::numeric, 1) AS pct_account_b,
       ROUND((b.pct_account - a.pct_account)::numeric, 1) AS gap_account_pp,
       ROUND((b.pct_fin_inst - a.pct_fin_inst)::numeric, 1) AS gap_fin_inst_pp,
       RANK() OVER (ORDER BY ABS(b.pct_account - a.pct_account) DESC) AS rank_by_gap
FROM rates a
JOIN rates b ON b.pair = a.pair AND a.side = 'a' AND b.side = 'b'
ORDER BY rank_by_gap;
