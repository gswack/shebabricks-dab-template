# Security Notes

## If the deployment service principal's secret leaks

The SP is a workspace **admin** (required: it creates the two groups and assigns
them to the workspace before deploy, and those calls need an account or
workspace admin). So a holder of the secret could:

- create users, groups and service principals (including a backdoor SP), and
  read all workspace content
- read, re-grant or drop anything in the dev and prod catalogs it owns, and
  create more catalogs (it has CREATE CATALOG on the metastore)
- burn DBUs on jobs and warehouse queries
- use the metastore privileges held by workspace admins: verified via
  `SHOW GRANTS ON METASTORE`, these include CREATE SHARE, CREATE RECIPIENT and
  CREATE EXTERNAL LOCATION, so sharing tables to an outside recipient (data
  exfiltration) is a plausible path, though I did not test whether Delta
  Sharing works in Free Edition.

The data is synthetic, so the real damage is a governance failure, not a
privacy breach.

## Mitigation

- The SP is used only for deployment, so the secret is rotatable without
  affecting any human user; it lives only in GitHub secrets and an uncommitted
  local file, never in the repo.
- It is a workspace admin, not an account admin, it cannot manage other
  workspaces or account configuration.
- No cloud credentials exist in the workspace, so an external location would
  need the attacker's own IAM role or key.
- Everything the pipeline creates is rebuildable from the repo, so damage is
  recoverable by rotating the secret and re-deploying.

## Considered and rejected

- **A narrower OAuth scope:** kept `all-apis`, since deployment uses jobs,
  workspace, Unity Catalog, alerts and account SCIM APIs. I did not test narrower.
- **Revoking CREATE CATALOG after setup:** would close catalog proliferation,
  but the job itself creates the catalog, so a reviewer's from-scratch run fails.
- **Group-manager role instead of admin:** does not work, the
  workspace-assignment call still requires an admin, so admin is the minimum
  that makes the automation possible.

## Open risk

PR checks run with the SP's (admin) secrets and I did not set up branch
protection or required reviews. The highest-value remaining mitigation if this
were a real project.
