-- v_addon_services: one row per (internet customer, add-on service), i.e. the six
-- add-on columns unpivoted to long format. Customers without internet are excluded,
-- because for them every add-on is "No internet service", not a choice they made.
CREATE OR REPLACE VIEW v_addon_services AS
SELECT customer_id, churned, monthly_charges, internet_service, service, has_service
FROM (
    UNPIVOT (SELECT * FROM customers WHERE internet_service <> 'No')
    ON online_security, online_backup, device_protection, tech_support, streaming_tv, streaming_movies
    INTO NAME service VALUE has_service
);

-- v_customer_risk: customers joined to their out-of-fold churn score from the model.
CREATE OR REPLACE VIEW v_customer_risk AS
SELECT c.*, s.churn_probability, s.risk_decile
FROM customers c
JOIN customer_scores s USING (customer_id);
