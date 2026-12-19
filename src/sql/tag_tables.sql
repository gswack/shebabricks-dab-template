EXECUTE IMMEDIATE 'ALTER TABLE `' || :catalog_name || '`.bronze.sample_visits SET TAGS ("env" = "' || :env || '", "domain" = "' || :domain || '", "cost_center" = "' || :cost_center || '", "data_classification" = "restricted")';

EXECUTE IMMEDIATE 'ALTER TABLE `' || :catalog_name || '`.silver.sample_visits_clean SET TAGS ("env" = "' || :env || '", "domain" = "' || :domain || '", "cost_center" = "' || :cost_center || '", "data_classification" = "restricted")';

EXECUTE IMMEDIATE 'ALTER TABLE `' || :catalog_name || '`.gold.daily_visit_counts SET TAGS ("env" = "' || :env || '", "domain" = "' || :domain || '", "cost_center" = "' || :cost_center || '", "data_classification" = "internal")';
