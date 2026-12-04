-- Q10. Among internet customers, does the number of add-on services relate to churn?
SELECT
    num_addons,
    COUNT(*)                                       AS customers,
    ROUND(AVG(churned) * 100, 2)                   AS churn_rate_pct,
    ROUND(AVG(monthly_charges), 2)                 AS avg_monthly_charges
FROM customers
WHERE internet_service <> 'No'
GROUP BY num_addons
ORDER BY num_addons;
