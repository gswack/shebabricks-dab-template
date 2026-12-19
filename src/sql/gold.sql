USE CATALOG IDENTIFIER(:catalog_name);

CREATE OR REPLACE TABLE gold.daily_visit_counts AS
SELECT
  department,
  visit_date,
  coalesce(domain, :domain)            AS domain,
  coalesce(cost_center, :cost_center)  AS cost_center,
  count(*)                             AS visit_count
FROM silver.sample_visits_clean
GROUP BY department, visit_date, coalesce(domain, :domain), coalesce(cost_center, :cost_center);
