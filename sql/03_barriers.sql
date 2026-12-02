-- Why do people have no account at a financial institution?
-- Base: the people who were asked, i.e. no account at a financial institution. "Don't know" answers are left
-- out of the denominator (n_answered counts the rest). Weighted with wgt. Fewer than 30 answers show no share.
WITH answers AS (
    SELECT g.grp, m.reason, m.flag, r.wgt
    FROM respondents r
    CROSS JOIN LATERAL (VALUES
        ('too far', r.reason_far),
        ('too expensive', r.reason_expensive),
        ('lack documents', r.reason_documents),
        ('lack trust', r.reason_trust),
        ('religious reasons', r.reason_religion),
        ('lack money', r.reason_lack_money),
        ('family member has one', r.reason_family_has),
        ('no need', r.reason_no_need)) AS m(reason, flag)
    CROSS JOIN LATERAL (VALUES ('no account at a financial institution'), (r.account_type)) AS g(grp)
    WHERE r.account_fin = 0
),
shares AS (
    SELECT grp, reason, COUNT(flag) AS n_answered,
           100 * SUM(wgt * flag) / SUM(wgt) FILTER (WHERE flag IS NOT NULL) AS pct_yes
    FROM answers
    GROUP BY grp, reason
)
SELECT grp, reason, n_answered,
       CASE WHEN n_answered < 30 THEN NULL ELSE ROUND(pct_yes::numeric, 1) END AS pct_yes,
       RANK() OVER (PARTITION BY grp ORDER BY pct_yes DESC) AS rank_in_group
FROM shares
ORDER BY grp, rank_in_group;
