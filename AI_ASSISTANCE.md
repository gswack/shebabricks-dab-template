# AI Assistance Disclosure 

## What I built myself

- All setup preconditions: I created the Free Edition account, the service principals, the 
  OAuth and GitHub secrets and the local WSL environment.
- UI dashboards: I created the 3 charts on real system.billing.usage data.
- README: I wrote the first skeleton and the project tree. The Permission Model table, the Setup 
  template, and the Tagging, Design, and FinOps sections were drafted by the AI, and I reviewed and 
  corrected them.

## What Genie Code generated (and what I changed after)

*Note: I used Claude (Anthropic's chat app) for the code and the configuration.

- Initial drafts of the code and configuration: the bundle YAML, the SQL task files, the Python
  steps and group-creating script, and the CI workflow. I reviewed and ran the AI-generated drafts, found where it failed 
  (e.g. unquoted tag values, the serverless environment block, the CLI version) and reported it 
  back until it worked end-to-end.
- SECURITY.md: drafted by Genie Code,including the privilege verification it ran. I reviewed
  and corrected claims about my own setup.

## What was hardest to understand

For me, the concept I struggled with the most was authentication and identity, tying the service 
principal's permissions to the catalog `sheba_sandbox_dev`. The CLI authenticated with a leftover 
browser login and ignored the service principal's variables, plus the ownership conflict in the 
fresh-clone test.

## Three things I learned about Databricks

1. Catalog created by job VS created manually:
   A catalog created by the job is owned by the run-as SP, which does not need any manual grants. 
   A catalog created by a human needs individual grants (e.g. MANAGE, APPLY TAG, USE CATALOG, 
   CREATE SCHEMA). 
2. Data groups can be automatically created by the push-to-main command in GitHub, triggerring the 
   python create_group.py script in the databricks platform. This adheres to the "Groups are NOT
   manual" note in the assignment. 
3. Databricks CLI:
   How to use the databricks CLI to repeatedly deploy and run the databricks bundle,
   which rebuilds the catalog, schemas, grants, tags and pipeline from scratch.
