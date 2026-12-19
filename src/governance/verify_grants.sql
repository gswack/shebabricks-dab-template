SELECT 'CATALOG' AS object_type, catalog_name AS object_name, grantee, privilege_type
FROM IDENTIFIER(:catalog_name || '.information_schema.catalog_privileges')
UNION ALL
SELECT 'SCHEMA', schema_name, grantee, privilege_type
FROM IDENTIFIER(:catalog_name || '.information_schema.schema_privileges')
ORDER BY object_type, object_name, grantee, privilege_type;
