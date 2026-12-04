-- Q12. Does the churn model rank customers well? Actual churn by predicted-risk decile
-- (decile 1 = highest predicted risk). Scores are out-of-fold: no customer is scored by a
-- model that saw that customer during training.
SELECT
    risk_decile,
    COUNT(*)                                                            AS customers,
    ROUND(MIN(churn_probability), 4)                                    AS min_probability,
    ROUND(MAX(churn_probability), 4)                                    AS max_probability,
    SUM(churned)::INTEGER                                                        AS actual_churners,
    ROUND(AVG(churned) * 100, 2)                                        AS actual_churn_rate_pct,
    ROUND(AVG(churned) / (SELECT AVG(churned) FROM v_customer_risk), 2) AS lift,
    ROUND(SUM(SUM(churned)::INTEGER) OVER (ORDER BY risk_decile) * 100.0
          / SUM(SUM(churned)::INTEGER) OVER (), 2)                               AS cumulative_churner_capture_pct
FROM v_customer_risk
GROUP BY risk_decile
ORDER BY risk_decile;
