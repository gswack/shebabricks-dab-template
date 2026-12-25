"""Validate Unity Catalog tags on the catalog, schemas and tables.

Read-only governance gate: asserts the tags applied by apply_tags.sql and
tag_tables.sql and fails the task when any tag is missing, unexpected, or
has the wrong value. Idempotent by construction — it never writes anything.
"""

import re
import sys
from collections import defaultdict

from pyspark.sql import SparkSession

catalog, env, domain, cost_center = sys.argv[1:5]
spark = SparkSession.builder.getOrCreate()

if not re.fullmatch(r"[A-Za-z0-9_]+", catalog):
    print(f"tag validation FAILED: invalid catalog name {catalog!r}")
    sys.exit(1)

base_tags = {"env": env, "domain": domain, "cost_center": cost_center}
classification = {"bronze": "restricted", "silver": "restricted", "gold": "internal"}
violations = []


def check(object_desc, expected, actual):
    for name in sorted(set(expected) | set(actual)):
        if name not in actual:
            violations.append(f"{object_desc}: missing tag {name!r} (expected {expected[name]!r})")
        elif name not in expected:
            violations.append(f"{object_desc}: unexpected tag {name!r}={actual[name]!r}")
        elif actual[name] != expected[name]:
            violations.append(f"{object_desc}: tag {name!r} is {actual[name]!r}, expected {expected[name]!r}")


rows = spark.sql(
    f"SELECT tag_name, tag_value FROM `{catalog}`.information_schema.catalog_tags"
).collect()
check(f"catalog {catalog}", {**base_tags, "data_classification": "restricted"},
      {r.tag_name: r.tag_value for r in rows})

for schema, level in classification.items():
    rows = spark.sql(f"""
        SELECT tag_name, tag_value FROM `{catalog}`.information_schema.schema_tags
        WHERE schema_name = '{schema}'
    """).collect()
    check(f"schema {catalog}.{schema}", {**base_tags, "data_classification": level},
          {r.tag_name: r.tag_value for r in rows})

# Every table must carry all four tags with its schema's classification,
# including tables with no tags at all (which never appear in table_tags).
rows = spark.sql(f"""
    SELECT t.table_schema, t.table_name, g.tag_name, g.tag_value
    FROM `{catalog}`.information_schema.tables t
    LEFT JOIN `{catalog}`.information_schema.table_tags g
      ON t.table_schema = g.schema_name AND t.table_name = g.table_name
    WHERE t.table_schema IN ('bronze', 'silver', 'gold')
""").collect()

table_names = set()
table_tags = defaultdict(dict)
for r in rows:
    table_names.add((r.table_schema, r.table_name))
    if r.tag_name is not None:
        table_tags[(r.table_schema, r.table_name)][r.tag_name] = r.tag_value

for schema, table in sorted(table_names):
    check(f"table {catalog}.{schema}.{table}",
          {**base_tags, "data_classification": classification[schema]},
          table_tags.get((schema, table), {}))

if violations:
    print(f"tag validation FAILED with {len(violations)} violation(s):")
    for v in violations:
        print(f"  - {v}")
    sys.exit(1)

print(f"Tag validation passed: catalog, {len(classification)} schemas, "
      f"{len(table_names)} tables all correctly tagged.")
