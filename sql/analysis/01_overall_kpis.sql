-- Q1. How big is the churn problem? Customers, churn rate, and monthly revenue lost.
-- "Churned" = left within the last month (the dataset's definition).
SELECT
    COUNT(*)                                                          AS customers,
    SUM(churned)::INTEGER                                                      AS churned_customers,
    ROUND(AVG(churned) * 100, 2)                                      AS churn_rate_pct,
    ROUND(SUM(monthly_charges), 2)                                    AS monthly_revenue,
    ROUND(SUM(monthly_charges) FILTER (WHERE churned = 1), 2)         AS churned_monthly_revenue,
    ROUND(SUM(monthly_charges) FILTER (WHERE churned = 1)
          / SUM(monthly_charges) * 100, 2)                            AS revenue_churn_pct,
    ROUND(AVG(monthly_charges) FILTER (WHERE churned = 1), 2)         AS avg_monthly_charges_churned,
    ROUND(AVG(monthly_charges) FILTER (WHERE churned = 0), 2)         AS avg_monthly_charges_retained,
    ROUND(MEDIAN(tenure_months) FILTER (WHERE churned = 1), 1)        AS median_tenure_churned,
    ROUND(MEDIAN(tenure_months) FILTER (WHERE churned = 0), 1)        AS median_tenure_retained
FROM customers;
