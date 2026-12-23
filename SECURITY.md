# Security Notes

## If the deployment service principal's secret leaks

Whoever has the secret can do everything the SP can do. The SP created, and so
owns, both catalogs (dev and prod). With that they could read all the data in
them, change who has access (including granting themselves or others access to
the bronze and silver layers), and drop schemas and tables. The SP also has
CREATE CATALOG on the metastore, so they could create more catalogs, and they
could run jobs and queries on the warehouse, which uses up DBUs. The data is
sample data, not real patients, so the real damage here would be a
governance failure, not a privacy breach.

What limits it: the SP is not a workspace admin and has no account roles, so it
cannot manage users, groups or other service principals. I did not grant it any
external locations, storage credentials, connections or Delta Sharing rights, so
as far as I know it has no path to S3 or to sharing data with outside parties.
Anything it runs executes with its own privileges only.

## What I did about it

- The SP is not a workspace admin and only has the entitlements it needs.
- The secret is only in GitHub Actions secrets and in a local file that is not
  committed. The repo contains no credentials.
- The prod deploy is a manual workflow and never runs the job. This only
  protects against mistakes: someone holding the secret could still deploy prod.
- The SP is used only for deployment, so rotating or deleting the secret does
  not affect any human user. It does break the CI and prod deploys until the
  GitHub secrets are updated.

## What I considered and did not do

- **A separate SP per environment.** It would stop a dev leak from touching prod,
  but the assignment asks for one deployment SP, so I kept one.
- **A narrower OAuth scope.** I kept `all-apis`, because deploying uses many
  APIs (jobs, workspace files, Unity Catalog). I did not test narrower scopes.
- **Revoking CREATE CATALOG after setup.** It would close the "create more
  catalogs" path, but the job creates the catalog, so a reviewer's
  from-scratch run would fail.

## Open risk

The PR check runs with the SP's secrets, so anyone who can open a pull request
from a branch in this repository could change the workflow and run code with
the SP's credentials. I did not set up branch protection, required reviews or
GitHub environments with approvals. In a real project I would, and I would
also pin databricks/setup-cli to a release or commit SHA.
