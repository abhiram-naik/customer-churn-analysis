-- Q13. Who should the retention team call? Customers who are still active but sit in the
-- top two risk deciles, grouped by contract and internet service, with their monthly revenue.
SELECT
    contract,
    internet_service,
    COUNT(*)                                       AS active_high_risk_customers,
    ROUND(SUM(monthly_charges), 2)                 AS monthly_revenue,
    ROUND(AVG(churn_probability) * 100, 1)         AS avg_predicted_risk_pct,
    ROUND(AVG(tenure_months), 1)                   AS avg_tenure_months
FROM v_customer_risk
WHERE churned = 0 AND risk_decile <= 2
GROUP BY contract, internet_service
ORDER BY monthly_revenue DESC;
