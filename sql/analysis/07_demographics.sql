-- Q7. Do customer demographics relate to churn? (four attributes stacked into one table)
WITH long AS (
    SELECT 'gender' AS attribute, gender AS value, churned FROM customers
    UNION ALL SELECT 'senior_citizen', senior_citizen, churned FROM customers
    UNION ALL SELECT 'partner', partner, churned FROM customers
    UNION ALL SELECT 'dependents', dependents, churned FROM customers
)
SELECT
    attribute,
    value,
    COUNT(*)                                       AS customers,
    SUM(churned)::INTEGER                                   AS churned_customers,
    ROUND(AVG(churned) * 100, 2)                   AS churn_rate_pct
FROM long
GROUP BY attribute, value
ORDER BY attribute, value;
