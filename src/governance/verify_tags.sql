SELECT 'CATALOG' AS object_type, catalog_name AS object_name, tag_name, tag_value
FROM IDENTIFIER(:catalog_name || '.information_schema.catalog_tags')
UNION ALL
SELECT 'SCHEMA', schema_name, tag_name, tag_value
FROM IDENTIFIER(:catalog_name || '.information_schema.schema_tags')
ORDER BY object_type, object_name, tag_name;
