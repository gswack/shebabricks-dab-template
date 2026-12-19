EXECUTE IMMEDIATE 'GRANT USE CATALOG ON CATALOG `' || :catalog_name || '` TO `' || :engineer_group || '`';
EXECUTE IMMEDIATE 'GRANT USE CATALOG ON CATALOG `' || :catalog_name || '` TO `' || :analyst_group  || '`';

EXECUTE IMMEDIATE 'GRANT USE SCHEMA, SELECT, MODIFY, CREATE TABLE, READ VOLUME, WRITE VOLUME ON SCHEMA `' || :catalog_name || '`.bronze TO `' || :engineer_group || '`';
EXECUTE IMMEDIATE 'GRANT USE SCHEMA, SELECT, MODIFY, CREATE TABLE ON SCHEMA `' || :catalog_name || '`.silver TO `' || :engineer_group || '`';
EXECUTE IMMEDIATE 'GRANT USE SCHEMA, SELECT, MODIFY, CREATE TABLE ON SCHEMA `' || :catalog_name || '`.gold TO `' || :engineer_group || '`';

EXECUTE IMMEDIATE 'GRANT USE SCHEMA, SELECT ON SCHEMA `' || :catalog_name || '`.gold TO `' || :analyst_group || '`';
