%python
#!/usr/bin/env python3
"""Bootstrap the account-level groups the bundle expects, before deploy.

- Account-level groups only, via the Account Groups API on the workspace
  host (/api/2.0/account/scim/v2/Groups). Workspace-local groups are a
  governance dead end.
- Idempotent: creates only what is missing; never deletes or modifies.
- Allowlisted: only the names in ALLOWED_GROUPS are ever touched.
- Grants nothing: every UC privilege stays in src/sql/grants_<env>.sql.
- Fails loudly: prints the exact API error so the fallback can be documented.
"""

import sys

from databricks.sdk import WorkspaceClient

# Single source of truth for group names. Keep in sync with the
# engineer_group / analyst_group bundle variables in databricks.yml.
ALLOWED_GROUPS = ["data_engineers", "data_analysts"]

# Workspace assignment grants access to the workspace only, no entitlements,
# no admin. Assignment is what makes an account group grantable in UC.
WORKSPACE_PERMISSIONS = ["USER"]


def find_account_group(w, name):
    resp = w.api_client.do(
        "GET",
        "/api/2.0/account/scim/v2/Groups",
        query={"filter": f'displayName eq "{name}"'},
    )
    for g in resp.get("Resources", []):
        if g.get("displayName") == name:
            return g
    return None


def main():
    """
    Auth comes from DATABRICKS_HOST, DATABRICKS_CLIENT_ID and
    DATABRICKS_CLIENT_SECRET — the same variables the CLI already uses,
    so local and CI run identically.
    """

    w = WorkspaceClient()

    for name in ALLOWED_GROUPS:
        group = find_account_group(w, name)
        if group is None:
            group = w.api_client.do(
                "POST", "/api/2.0/account/scim/v2/Groups",
                body={"displayName": name},
            )
            print(f"created account group {name} ({group['id']})")
        else:
            print(f"account group {name} already exists ({group['id']})")

        # Idempotent: setting the assignment again is a no-op.
        w.api_client.do(
            "PUT",
            f"/api/2.0/preview/permissionassignments/principals/{group['id']}",
            body={"permissions": WORKSPACE_PERMISSIONS},
        )
        print(f"assigned {name} to this workspace")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"group bootstrap failed: {e}", file=sys.stderr)
        sys.exit(1)
