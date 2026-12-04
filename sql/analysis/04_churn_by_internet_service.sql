-- Q4. Does the type of internet service matter, after looking at price too?
SELECT
    internet_service,
    COUNT(*)                                                           AS customers,
    SUM(churned)::INTEGER                                                       AS churned_customers,
    ROUND(AVG(churned) * 100, 2)                                       AS churn_rate_pct,
    ROUND(AVG(monthly_charges), 2)                                     AS avg_monthly_charges,
    ROUND(SUM(monthly_charges) FILTER (WHERE churned = 1), 2)          AS churned_monthly_revenue,
    ROUND(SUM(monthly_charges) FILTER (WHERE churned = 1) * 100.0
          / SUM(SUM(monthly_charges) FILTER (WHERE churned = 1)) OVER (), 2) AS lost_revenue_share_pct
FROM customers
GROUP BY internet_service
ORDER BY churn_rate_pct DESC;
