-- Which segments are least likely to have an account, and who uses only mobile money?
-- Shares are weighted with wgt. n_eff is the Kish effective sample size, used later for intervals.
-- A segment with fewer than 30 respondents shows no share.
WITH seg AS (
    SELECT 'all' AS dimension, 'all adults' AS segment, wgt, account_type FROM respondents
    UNION ALL
    SELECT 'gender', CASE WHEN is_female = 1 THEN 'women' ELSE 'men' END, wgt, account_type FROM respondents
    UNION ALL
    SELECT 'area', CASE WHEN is_rural = 1 THEN 'rural' ELSE 'urban' END, wgt, account_type FROM respondents
    UNION ALL
    SELECT 'income', CASE WHEN poorest_40 = 1 THEN 'poorest 40%' ELSE 'richer 60%' END, wgt, account_type
    FROM respondents
    UNION ALL
    SELECT 'income quintile', 'Q' || income_quintile, wgt, account_type FROM respondents
    UNION ALL
    SELECT 'age', age_band, wgt, account_type FROM respondents
    UNION ALL
    SELECT 'education', education, wgt, account_type FROM respondents WHERE education IS NOT NULL
    UNION ALL
    SELECT 'workforce', CASE WHEN in_workforce = 1 THEN 'in workforce' ELSE 'out of workforce' END, wgt, account_type
    FROM respondents
)
SELECT dimension, segment, COUNT(*) AS n,
       ROUND((SUM(wgt) ^ 2 / SUM(wgt ^ 2))::numeric, 1) AS n_eff,
       CASE WHEN COUNT(*) < 30 THEN NULL ELSE ROUND((100 * SUM(wgt) FILTER (WHERE account_type <> 'no account')
            / SUM(wgt))::numeric, 1) END AS pct_account,
       CASE WHEN COUNT(*) < 30 THEN NULL ELSE ROUND((100 * SUM(wgt) FILTER (WHERE account_type = 'financial institution')
            / SUM(wgt))::numeric, 1) END AS pct_fin_inst,
       CASE WHEN COUNT(*) < 30 THEN NULL ELSE ROUND((100 * SUM(wgt) FILTER (WHERE account_type = 'mobile money only')
            / SUM(wgt))::numeric, 1) END AS pct_mobile_only,
       CASE WHEN COUNT(*) < 30 THEN NULL ELSE ROUND((100 * SUM(wgt) FILTER (WHERE account_type = 'no account')
            / SUM(wgt))::numeric, 1) END AS pct_no_account
FROM seg
GROUP BY dimension, segment
ORDER BY dimension, segment;
