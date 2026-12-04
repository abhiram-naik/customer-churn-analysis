-- Q5. Does the way customers pay relate to churn? (automatic vs manual payment)
SELECT
    payment_method,
    auto_pay,
    COUNT(*)                                                           AS customers,
    SUM(churned)::INTEGER                                                       AS churned_customers,
    ROUND(AVG(churned) * 100, 2)                                       AS churn_rate_pct,
    ROUND(AVG(churned) FILTER (WHERE contract = 'Month-to-month') * 100, 2) AS churn_rate_month_to_month_pct
FROM customers
GROUP BY payment_method, auto_pay
ORDER BY churn_rate_pct DESC;
