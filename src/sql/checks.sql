USE CATALOG IDENTIFIER(:catalog_name);

SELECT
  (SELECT count(*) FROM bronze.sample_visits)                  AS bronze_rows,
  (SELECT count(*) FROM silver.sample_visits_clean)            AS silver_rows,
  (SELECT sum(visit_count) FROM gold.daily_visit_counts)       AS gold_total,
  (SELECT count(*) FROM gold.daily_visit_counts
    WHERE domain IS NULL OR cost_center IS NULL)               AS gold_null_dims;
