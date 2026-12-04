-- Q11. Which segments (contract x internet service x payment) lose the most monthly revenue?
-- Ranked with a window function; cumulative share shows how concentrated the losses are.
WITH seg AS (
    SELECT
        contract, internet_service, auto_pay,
        COUNT(*)                                                   AS customers,
        ROUND(AVG(churned) * 100, 2)                               AS churn_rate_pct,
        COALESCE(SUM(monthly_charges) FILTER (WHERE churned = 1), 0) AS churned_monthly_revenue
    FROM customers
    GROUP BY ALL
)
SELECT
    ROW_NUMBER() OVER (ORDER BY churned_monthly_revenue DESC, contract, internet_service, auto_pay) AS rank,
    contract, internet_service, auto_pay, customers, churn_rate_pct,
    ROUND(churned_monthly_revenue, 2)                                              AS churned_monthly_revenue,
    ROUND(churned_monthly_revenue * 100.0 / SUM(churned_monthly_revenue) OVER (), 2) AS lost_revenue_share_pct,
    ROUND(SUM(churned_monthly_revenue) OVER (ORDER BY churned_monthly_revenue DESC, contract, internet_service, auto_pay)
          * 100.0 / SUM(churned_monthly_revenue) OVER (), 2)                      AS cumulative_share_pct,
    ROUND(customers * 100.0 / SUM(customers) OVER (), 2)                           AS customer_share_pct
FROM seg
ORDER BY rank;
