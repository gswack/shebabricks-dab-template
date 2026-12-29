# ShebaBricks Platform

## Overview and Architecture
A Declarative Automation Bundle for Databricks Free Edition that provisions Unity Catalog governance, 
runs a bronze/silver/gold pipeline on the sample CSV, and records FinOps telemetry.

CSV → Volume → Bronze → Silver → Gold → checks / telemetry / tag validation.

## Databricks Setup
Requires the Databricks CLI >= 0.287 (CI uses 1.32.0).

The only manual precondition is the deployment SP. 
No metastore grant is needed: the SP is a workspace admin (below), and workspace admins already hold CREATE CATALOG on the metastore, confirmed by a fresh-workspace acceptance test.
The two groups are created before deploy by scripts/create_groups.py (account-level, allowlisted, idempotent; CI runs it automatically, and locally described in step 5).

The setup assumes a fresh workspace. If sheba_sandbox_dev already exists and is owned by a different service principal, 
deploy with a different catalog name (--var="catalog_name=<name>") or transfer ownership first.
Bundle variables are deployment-time: pass --var on bundle deploy, not bundle run, as a run always uses the values baked into the deployed job.

1. **Service principal.** Settings → Identity and access → Service principals → Manage → Add service principal.
     Enter a service principal name of your choice and check the following entitlements
   - Entitlements: check all three below. Each was added in response to a concrete
     GitHub Actions failure. The full security reasoning is in SECURITY.md.
     * **Workspace access:** the bundle deploy and job APIs are disabled without it. CI
       first failed with: `This API is disabled for users without the workspace-consume
       or workspace-access entitlements.` Of the two entitlements the error offers,
       workspace access is the one a deployment identity actually needs (it owns deployed
       workspace files); workspace-consume only covers consuming content shared by others.
     * **Databricks SQL access:** the job's SQL tasks run on the serverless warehouse.
       CI then failed with: `This API is disabled for users without the databricks-sql-access
       or workspace-consume entitlements.` The SQL entitlement is the narrower, purpose-fit
       choice for a pipeline that only runs SQL.
     * **Admin access:** `scripts/create_groups.py` creates the two account-level groups
       and assigns them to the workspace before deploy; both calls require an account or
       workspace admin. CI failed with: `PERMISSION_DENIED: Requesting user '***' must be
       an account admin or workspace admin to create an account group.` This is the one
       deliberate trade-off: least privilege would keep admin off, but then group
       automation is impossible and the assignment requires a manual admin step
       (documented in SECURITY.md, including the blast radius and mitigations).

   - Generate an OAuth secret with scope `all-apis`:
     In the SP details window, click on the Secrets tab and click Generate secret.
     Select number of days under Lifetime (e.g. 30), click the Add scope menu and enter `all-apis`.
     Check the checkbox and click Generate.
     Store the client ID and secret in a password manager or an uncommitted local file.

2. **SQL warehouse.** The bundle looks up a warehouse named `Serverless Starter Warehouse`.
   If your warehouse has a different name, change the lookup value in `databricks.yml`.
3. **GitHub secrets.** (only needed for the GitHub Actions workflows) 
   `DATABRICKS_HOST`, `DATABRICKS_CLIENT_ID`, `DATABRICKS_CLIENT_SECRET`.
4. **Get the code and authenticate locally.** Clone the repository, export the
   same three variables as environment variables (or configure a CLI profile with
   the service principal's credentials), and confirm the CLI resolves to your
   workspace host:
   ```bash
   git clone <repository-url>
   cd shebabricks-dab-template
   export DATABRICKS_HOST="https://<your-workspace-host>"  # Example: `https://dbc-3ed174bc-62b7.cloud.databricks.com/`
   export DATABRICKS_CLIENT_ID="<sp-application-id>"
   export DATABRICKS_CLIENT_SECRET="<secret>"
   databricks auth status
   ```
5. **Deploy and run.** 
   ```bash
   pip install databricks-sdk
   python scripts/create_groups.py
   databricks bundle deploy -t dev
   databricks bundle run medallion -t dev
   ```
   Expected: all 13 tasks succeed (green), the `checks` task returns 60 / 55 / 55 / 0,
   and validate_tags reports "Tag validation passed: catalog, 3 schemas, 4 tables all correctly tagged."

**Prod**: `databricks bundle deploy -t prod` only deploys; CI never runs the job in prod.
The job was run twice manually during testing (`databricks bundle run medallion -t prod`), which created
`sheba_sandbox_prod`, applied `grants_prod.sql` (engineers: read-only; analysts: gold only)
and produced the same 60 / 55 / 55 / 0 counts as dev.

## Permission Model
| Principal | Dev | Prod |
|---|---|---|
| `data_engineers` | `USE CATALOG`; on bronze/silver/gold: `USE SCHEMA`, `SELECT`, `MODIFY`, `CREATE TABLE` (plus read/write volume on bronze) | `USE CATALOG`, `USE SCHEMA`, `SELECT` only; writes happen through the pipeline |
| `data_analysts` | `USE CATALOG`; gold only: `USE SCHEMA`, `SELECT` | Same as dev |

Analysts have no access to bronze or silver. Grants are applied by
`src/sql/grants_<env>.sql` and verified by `src/governance/verify_grants.sql`.
To see the grants, open the verify_grants task output in the job run.

## Tagging Strategy 
Four plain Unity Catalog tags are applied to the catalog, all three schemas
(`apply_tags.sql`) and all tables (`tag_tables.sql`, re-applied on every run
because the tables are recreated; the telemetry table is tagged by `finops_telemetry.py` itself, since it is created after `tag_tables` runs).

| Tag | Value |
|---|---|
| `env` | `dev` / `prod` (bundle variable) |
| `domain` | `clinical_operations` (bundle variable) |
| `cost_center` | `CC-100` (bundle variable) |
| `data_classification` | `restricted` for the catalog, bronze and silver (patient-level data); `internal` for gold (aggregates only) |

The job carries the same env/domain/cost_center tags, which is what makes cost
attribution possible in `system.billing.usage`. 
`verify_tags.sql` lists all tags for review, and `src/governance/validate_tags.py` 
enforces the policy: it runs as the job's final task and fails the run if any object is missing, 
extra, or mis-tagged.

## Design 
- **One job:** `medallion` builds everything from scratch (catalog, grants,
  tags, pipeline, checks, telemetry), so one deploy and one run reproduce the environment.
- **Catalogs, schemas and grants are created by idempotent SQL tasks:** not bundle
  resources. The bundle's catalog resource failed on Free Edition with "Metastore
  storage root URL does not exist" (Default Storage). Trade-off: these objects are
  not tracked in bundle state, so there is no drift detection.
- **Groups are created by a pre-deploy script:** Free Edition has no account console, 
  but the Account Groups API is reachable through the workspace host 
  (/api/2.0/account/scim/v2/Groups); creating groups and assigning them to the workspace 
  requires an account or workspace admin, which is why the deployment SP carries the admin 
  entitlement.
- **Silver cleans first, then deduplicates on the business key:** Cleaning drops 3
  malformed rows (V050, whose date `2025-02-30` is impossible, and V051 and V052, which
  have no `patient_id`), leaving 57. A dedup on `visit_id` alone would keep all 57,
  because no `visit_id` repeats. The two rows the brief calls exact duplicates, V059 and
  V060, match V013 and V027 in every column except `visit_id`. Silver therefore
  deduplicates on (patient_id, department, visit_date, status, domain, cost_center),
  keeping the lowest `visit_id`, which gives 55 distinct visits. A second pass still
  guards `visit_id` uniqueness.
- **Idempotency:** `IF NOT EXISTS`, repeatable grants and tags, and
  `CREATE OR REPLACE TABLE`, so re-runs keep the counts at 60/55/55.
- **CLI pin:** CI on 0.287.0 didn't recognize `bundle.engine` and fell back to
  Terraform, whose download failed. CI is pinned to 1.32.0.
- **Selected sqlfluff layout rules are excluded (see .sqlfluff):** `.sqlfluff` excludes seven style rules (`LT01, LT02, LT05, LT08, LT09, AL03, RF04`:
  spacing, indentation, line length, CTE blank lines, select layout, aliasing and
  keyword-named columns). Parsing and all other rules still fail the PR check. The SQL uses
  hand-aligned columns and `EXECUTE IMMEDIATE` strings the linter can't format-check, and  
  reformatting it wasn't worth the effort.

## FinOps 
- **Real billing:** `system.billing.usage` holds DBUs by SKU, and job tags appear in
  `custom_tags`. The bundled dashboard shows total DBUs, DBUs by SKU over time,
  and DBUs by cost center and environment. Billing data lags by about a day and
  has no per-run detail.
- **Simulated telemetry:** the finops_telemetry task appends one row per run to
  `gold.finops_telemetry` (run_id, target_env, domain, cost_center,
  duration_seconds, rows_processed, simulated_dbu_cost), with
  `simulated_dbu_cost = duration_seconds / 3600 × 4` (an assumed 4 DBU/hour).
  This is a simulation because billing lags by about a day and has no per-run detail.
- **Attribution limit:** only a small share of workspace usage carries the job's tags
  (recent days: about 0.2–0.9 DBUs tagged out of 8–51 total), because the SQL tasks 
  run on the shared Starter Warehouse, whose usage carries the warehouse's tags 
  rather than the job's, and the untagged total also includes ad-hoc SQL editor queries. 
  The job-tagged rows are the Python tasks' serverless compute and the storage rows, 
  exactly what the cost-attribution chart shows.
- **How this maps to enterprise billing:** in production, cost comes from
  `system.billing.usage` (DBUs per SKU and job tags in `custom_tags`) priced with
  `system.billing.list_prices`, plus cloud cost tags (for example AWS cost
  allocation tags) on infrastructure outside Databricks compute, joined by tag to
  get total cost per cost center. Here, only the per-run `simulated_dbu_cost` is
  simulated; the dashboard reads real usage data.
- **Cost threshold alert:** an SQL alert (resources/finops_alert.yml) watches the 
  telemetry table: hourly, it evaluates whether any run in the last 24 hours had a 
  simulated cost above 0.25 DBUs (≈ a 4-minute run at the assumed 4 DBU/hour; 
  normal runs are ~0.05) and flips to TRIGGERED. 
  It deploys without an email subscriber, a subscriber must already exist in the target 
  workspace or alert creation fails, so to receive notifications, add your address 
  in the alert's UI.
- **Note:** In a freshly deployed workspace, the dashboard shows null/empty charts until 
  billing records land (about a day's lag). 
  The dashboard populates itself once the account has accumulated usage; 
  the query is SUM(usage_quantity), which is NULL over zero rows, not a failure.

## CI/CD Overview
**GitHub Actions** validates pull requests, deploys dev on merge, and deploys prod on manual trigger.
Workflow: `.github/workflows/ci_cd.yml` (Databricks CLI pinned to 1.32.0).

| Trigger | What runs |
|---|---|
| Pull request | Lint (ruff, sqlfluff) and `databricks bundle validate -t dev` |
| Push to `main` | `python scripts/create_groups.py`, then `bundle deploy -t dev`, then `bundle run medallion -t dev` |
| Manual (`workflow_dispatch`) | `python scripts/create_groups.py`, then `bundle deploy -t prod` only. It does not run the job. |

Auth uses the GitHub secrets `DATABRICKS_HOST`, `DATABRICKS_CLIENT_ID` and `DATABRICKS_CLIENT_SECRET`.

## Project Structure
```
shebabricks-dab-template/
├── .github
│   └── workflows
│       └── ci_cd.yml
├── .gitignore
├── .sqlfluff
├── AI_ASSISTANCE.md
├── README.md
├── SECURITY.md
├── databricks.yml
├── requirements-dev.txt
├── resources
│   ├── finops_alert.yml
│   ├── finops_dbu_usage_and_cost_attribution.dashboard.yml
│   └── pipeline_job.yml
├── ruff.toml
├── scripts
│   └── create_groups.py
└── src
    ├── dashboards
    │   └── finops_dbu_usage_and_cost_attribution.lvdash.json
    ├── data
    │   └── sample_visits.csv
    ├── governance
    │   ├── validate_tags.py
    │   ├── verify_grants.sql
    │   └── verify_tags.sql
    ├── pipeline
    │   ├── copy_csv.py
    │   └── finops_telemetry.py
    └── sql
        ├── apply_tags.sql
        ├── bronze.sql
        ├── checks.sql
        ├── gold.sql
        ├── grants_dev.sql
        ├── grants_prod.sql
        ├── setup_uc.sql
        ├── silver.sql
        └── tag_tables.sql
```
