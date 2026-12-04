-- Q8. Do customers on higher bills churn more?
SELECT
    monthly_charge_band,
    MIN(monthly_charges)                                               AS min_charges,
    MAX(monthly_charges)                                               AS max_charges,
    COUNT(*)                                                           AS customers,
    ROUND(AVG(churned) * 100, 2)                                       AS churn_rate_pct,
    ROUND(SUM(monthly_charges) FILTER (WHERE churned = 1), 2)          AS churned_monthly_revenue
FROM customers
GROUP BY monthly_charge_band
ORDER BY MIN(monthly_charges);
