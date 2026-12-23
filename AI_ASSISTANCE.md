# AI Assistance Disclosure 

This project was built with AI assistance, as permitted by the assignment. 

## What I built myself

- All setup preconditions: I created the Free Edition account, the service principals, the 
  OAuth and GitHub secrets and the local WSL environment.
- UI dashboards: I created the 3 charts on real system.billing.usage data.
- README: I wrote the first draft, the structure, setup steps, project tree and CI/CD 
  section
- Running, verification and debugging: every deploy, bundle run, re-run after a fix.
  When a run failed, I read the error and applied the fix, then confirmed it by
  running again.

## What Genie Code generated (and what I changed after)

- Initial drafts of the code and configuration: the bundle YAML, the SQL task files, the Python
  steps, and the CI workflow. I reviewed and ran the AI-generated drafts, found where it failed 
  (e.g. grant tags and the permissions model) and reported it back until it worked end-to-end.

## What was hardest to understand

For me, the concept I struggled with the most was authentication and identity. 
Connecting the service principal's permissions to the catalog `sheba_sandbox_dev`, as it failed
several times when running the `run medallion` databricks command.
I encountered identity issues when testing with a fresh clone and a new SP.

## Three things I learned about Databricks

1. **Catalog created by job VS created manually** 
   A catalog created by the job is owned by the run-as SP, which does not need any manual grants. 
   A catalog created by a human needs individual grants (e.g. MANAGE, APPLY TAG, USE CATALOG, 
   CREATE SCHEMA). 
2. **Using databricks CI workflow** 
   How to use the databricks yaml file to run tasks as part of the databricks run, similar to running 
   a GitHub Actions CI workflow. 
3. **Databricks CLI**
   How to use the databricks CLI to repeatedly deploy and run the databricks bundle automatically,
   which rebuilds the catalog, schemas, grants, tags and pipeline from scratch.
