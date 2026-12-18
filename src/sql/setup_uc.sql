CREATE CATALOG IF NOT EXISTS IDENTIFIER(:catalog_name);
USE CATALOG IDENTIFIER(:catalog_name);

CREATE SCHEMA IF NOT EXISTS bronze COMMENT 'Raw ingested data';
CREATE SCHEMA IF NOT EXISTS silver COMMENT 'Cleaned and deduplicated data';
CREATE SCHEMA IF NOT EXISTS gold   COMMENT 'Analyst-ready aggregates';

CREATE VOLUME IF NOT EXISTS bronze.raw_files COMMENT 'Landing zone for the source CSV';
