-- Q9. Is the tenure effect just the contract effect? Churn rate for every contract x tenure cell.
SELECT
    contract,
    tenure_band,
    COUNT(*)                                       AS customers,
    SUM(churned)::INTEGER                                   AS churned_customers,
    ROUND(AVG(churned) * 100, 2)                   AS churn_rate_pct
FROM customers
GROUP BY contract, tenure_band
ORDER BY contract, tenure_band;
