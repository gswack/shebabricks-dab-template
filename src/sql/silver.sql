USE CATALOG IDENTIFIER(:catalog_name);

CREATE OR REPLACE TABLE silver.sample_visits_clean AS
WITH cleaned AS (
  SELECT
    trim(visit_id)                          AS visit_id,
    trim(patient_id)                        AS patient_id,
    initcap(trim(department))               AS department,
    try_to_date(visit_date, 'yyyy-MM-dd')   AS visit_date,
    initcap(trim(status))                   AS status,
    trim(domain)                            AS domain,
    trim(cost_center)                       AS cost_center,
    _ingested_at, _env, _domain
  FROM bronze.sample_visits
  WHERE patient_id IS NOT NULL
    AND trim(patient_id) <> ''
    AND try_to_date(visit_date, 'yyyy-MM-dd') IS NOT NULL
),
dedup AS (
  SELECT *,
    row_number() OVER (
      PARTITION BY patient_id, department, visit_date, status, domain, cost_center
      ORDER BY visit_id
    ) AS rn
  FROM cleaned
)
SELECT visit_id, patient_id, department, visit_date, status, domain, cost_center,
       _ingested_at, _env, _domain
FROM dedup
WHERE rn = 1
QUALIFY row_number() OVER (PARTITION BY visit_id ORDER BY _ingested_at) = 1;
