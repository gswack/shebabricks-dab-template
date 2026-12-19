EXECUTE IMMEDIATE 'ALTER CATALOG `' || :catalog_name || '` SET TAGS ("env" = "' || :env || '", "domain" = "' || :domain || '", "cost_center" = "' || :cost_center || '", "data_classification" = "restricted")';

EXECUTE IMMEDIATE 'ALTER SCHEMA `' || :catalog_name || '`.bronze SET TAGS ("env" = "' || :env || '", "domain" = "' || :domain || '", "cost_center" = "' || :cost_center || '", "data_classification" = "restricted")';

EXECUTE IMMEDIATE 'ALTER SCHEMA `' || :catalog_name || '`.silver SET TAGS ("env" = "' || :env || '", "domain" = "' || :domain || '", "cost_center" = "' || :cost_center || '", "data_classification" = "restricted")';

EXECUTE IMMEDIATE 'ALTER SCHEMA `' || :catalog_name || '`.gold SET TAGS ("env" = "' || :env || '", "domain" = "' || :domain || '", "cost_center" = "' || :cost_center || '", "data_classification" = "internal")';
