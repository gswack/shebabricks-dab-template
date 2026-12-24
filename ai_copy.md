# AI Assistance Disclosure 

This project was built with AI assistance, as permitted by the assignment. 

## What I built myself

- Setup preconditions: I created the Free Edition account, the service principals, the 
  OAuth and GitHub secrets and the WSL setup.
- UI dashboards: I created the 3 charts on real system.billing.usage data.
- README: I wrote the first draft and revised it, the structure, setup steps, project tree and CI/CD section
- Verification and debugging: I noticed a mistmach in the run results and found an ownership conflict in the clean-clone test.


- The architecture and all engineering decisions: the medallion layout, the choice of
  SQL tasks over bundle resources (and the Free Edition trade-offs that forced it),
  the permission model, the tagging strategy, and the deduplication business key.
- The debugging and verification: I ran every deploy and bundle run myself, read the
  failure messages, and confirmed every fix by re-running and checking outputs.
- The final review pass: every line in this repo was read, corrected where needed, and
  owned by me before being committed.

## What Genie Code generated (and what I changed after)

- Initial drafts of the code and configuration: the bundle YAML, the SQL task files, the Python
  steps, and the CI workflow. I ran the AI-generated code, found where it failed (e.g. grant tags 
  and the permissions model) and reported it back until it worked.

## What was hardest to understand

For me, the concept I struggled with the most was authentication and identity. 
Connecting the service principal's permissions to the catalog `sheba_sandbox_dev`, as it failed
several times when running the `run medallion` databricks command.
Using invalid identity when cloning a new repo and creating a new SP.



used, and running the 
- The Unity Catalog privilege model. Ownership, MANAGE, APPLY TAG, and
  USE CATALOG/CREATE SCHEMA are all separate; holding one does not grant another,
  and the error messages only tell you the one that is missing. Getting a green
  end-to-end run required understanding all of them.
- Service principal identity resolution: UC SQL addresses service principals by
  application ID, not display name — `GRANT ... TO `test_sp`` fails with
  PRINCIPAL_DOES_NOT_EXIST.
- Free Edition limits: no account console or account-level SCIM (manual groups),
  and the bundle's catalog resource failing with a metastore storage-root error,
  which pushed catalog creation into SQL tasks.
- Billing granularity: `system.billing.usage` lags by roughly a day and has no
  per-run detail, which is why the telemetry task simulates per-run cost.

## Three things I learned about Databricks

1. **Catalog created by job VS created manually** 
   A catalog created by the job is owned by the run-as service principal, which does not need manual 
   grants. A catalog pre-created by a human needs individual grants (e.g. MANAGE, APPLY TAG, USE 
   CATALOG, CREATE SCHEMA). 
2. **Using databricks CI workflow** 
   How to use the databricks yaml file to run tasks as part of the databricks run, similar to running a GiHub Actions CI workflow. 
3. **Databricks CLI**
   How to use the databricks CLI to deploy and run the databricks bundle automatically.
