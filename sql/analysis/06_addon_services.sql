-- Q6. Among internet customers, how does churn differ with vs without each add-on service?
SELECT
    service,
    COUNT(*) FILTER (WHERE has_service = 'Yes')                         AS customers_with,
    ROUND(AVG(churned) FILTER (WHERE has_service = 'Yes') * 100, 2)     AS churn_rate_with_pct,
    COUNT(*) FILTER (WHERE has_service = 'No')                          AS customers_without,
    ROUND(AVG(churned) FILTER (WHERE has_service = 'No') * 100, 2)      AS churn_rate_without_pct,
    ROUND((AVG(churned) FILTER (WHERE has_service = 'No')
         - AVG(churned) FILTER (WHERE has_service = 'Yes')) * 100, 2)   AS gap_pct_points
FROM v_addon_services
GROUP BY service
ORDER BY gap_pct_points DESC;
