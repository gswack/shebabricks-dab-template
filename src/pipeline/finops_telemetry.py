import sys
from datetime import datetime, timezone

from pyspark.sql import SparkSession

run_id, env, domain, cost_center, catalog, start_iso = sys.argv[1:7]

# Simulation constants, documented in the README.
# Assumption: a 2X-Small SQL warehouse burns about 4 DBU per hour.
DBU_PER_HOUR = 4.0

spark = SparkSession.builder.getOrCreate()

start = datetime.fromisoformat(start_iso.replace("Z", "+00:00"))
if start.tzinfo is None:
    start = start.replace(tzinfo=timezone.utc)
duration_seconds = round((datetime.now(timezone.utc) - start).total_seconds(), 2)

rows_processed = spark.sql(
    f"SELECT count(*) FROM `{catalog}`.silver.sample_visits_clean"
).first()[0]

simulated_dbu_cost = round(duration_seconds / 3600 * DBU_PER_HOUR, 4)

table = f"`{catalog}`.gold.finops_telemetry"
spark.sql(f"""
CREATE TABLE IF NOT EXISTS {table} (
  run_id STRING, target_env STRING, domain STRING, cost_center STRING,
  duration_seconds DOUBLE, rows_processed BIGINT, simulated_dbu_cost DOUBLE,
  recorded_at TIMESTAMP
)""")
spark.sql(f"""
INSERT INTO {table} VALUES (
  '{run_id}', '{env}', '{domain}', '{cost_center}',
  {duration_seconds}, {rows_processed}, {simulated_dbu_cost}, current_timestamp()
)""")
spark.sql(f"""
ALTER TABLE {table} SET TAGS (
  "env" = "{env}", "domain" = "{domain}",
  "cost_center" = "{cost_center}", "data_classification" = "internal"
)""")

print(f"telemetry: run={run_id} env={env} duration_s={duration_seconds} "
      f"rows={rows_processed} simulated_dbu={simulated_dbu_cost}")
