-- Q2. Which contract types churn? Share of customers vs share of churners and lost revenue.
SELECT
    contract,
    COUNT(*)                                                           AS customers,
    SUM(churned)::INTEGER                                                       AS churned_customers,
    ROUND(AVG(churned) * 100, 2)                                       AS churn_rate_pct,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2)                 AS customer_share_pct,
    ROUND(SUM(churned)::INTEGER * 100.0 / SUM(SUM(churned)::INTEGER) OVER (), 2)         AS churner_share_pct,
    ROUND(SUM(monthly_charges) FILTER (WHERE churned = 1), 2)          AS churned_monthly_revenue
FROM customers
GROUP BY contract
ORDER BY churn_rate_pct DESC;
