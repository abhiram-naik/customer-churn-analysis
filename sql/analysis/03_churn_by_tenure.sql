-- Q3. When in the customer lifetime does churn happen?
-- Note: this is a snapshot, so each band holds the customers who are at that tenure today.
SELECT
    tenure_band,
    COUNT(*)                                                           AS customers,
    SUM(churned)::INTEGER                                                       AS churned_customers,
    ROUND(AVG(churned) * 100, 2)                                       AS churn_rate_pct,
    ROUND(SUM(churned)::INTEGER * 100.0 / SUM(SUM(churned)::INTEGER) OVER (), 2)         AS churner_share_pct,
    ROUND(SUM(SUM(churned)::INTEGER) OVER (ORDER BY tenure_band) * 100.0
          / SUM(SUM(churned)::INTEGER) OVER (), 2)                              AS cumulative_churner_share_pct
FROM customers
GROUP BY tenure_band
ORDER BY tenure_band;
