-- How do people with and without an account save, borrow and pay?
-- Groups: all adults, and each account type. Informal savings clubs are the main thing a new savings
-- product would compete with. "Don't know" answers are left out of the denominator. Weighted with wgt.
WITH answers AS (
    SELECT g.grp, m.metric, m.flag, r.wgt
    FROM respondents r
    CROSS JOIN LATERAL (VALUES
        ('saved in the past year', r.saved),
        ('saved at a financial institution', r.saved_fin_inst),
        ('saved in an informal savings club', r.saved_informal_club),
        ('borrowed in the past year', r.borrowed),
        ('borrowed from a financial institution', r.borrowed_fin_inst),
        ('borrowed from family or friends', r.borrowed_family_friends),
        ('made or received a digital payment', r.any_digital_payment),
        ('owns a mobile phone', r.owns_mobile),
        ('has internet access', r.has_internet)) AS m(metric, flag)
    CROSS JOIN LATERAL (VALUES ('all adults'), (r.account_type)) AS g(grp)
)
SELECT grp, metric, COUNT(flag) AS n_answered,
       CASE WHEN COUNT(flag) < 30 THEN NULL ELSE
            ROUND((100 * SUM(wgt * flag) / SUM(wgt) FILTER (WHERE flag IS NOT NULL))::numeric, 1) END AS pct_yes
FROM answers
GROUP BY grp, metric
ORDER BY grp, metric;
