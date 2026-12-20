PASTE BLOCK
Goal: idempotent, dry-run-by-default tooling that sets up a lead pipeline on self-hosted Twenty CRM, plus an n8n workflow.
Works: docker-compose.yml (Twenty v2.65.1, Postgres 16, Redis 7, loopback only, ports 3010/5442/6389) starts and /healthz returns 200.
Not done: steps 2-9 (scripts, workflow, tests, Makefile, CI, README, LICENSE, self-check).
Blocker: no API key yet. A fresh Twenty has no workspace, and API shapes cannot be verified without one.
Next: create a workspace (sign-up in the browser at http://127.0.0.1:3010), then make an API key in Settings > APIs & Webhooks.

# Goal
See paste block.

# Done (VERIFIED)
- Step 1: compose file validates (`docker compose config -q` rc=0). Image twentycrm/twenty:v2.65.1 listed on Docker Hub and pulled. Stack started, /healthz = 200. Commit 990431a.
- git user.email set locally to the noreply address.

# In progress
- Step 2 (scripts). Nothing written yet.

# Broken or unknown
- API shapes UNVERIFIED. Docs say: REST POST /rest/metadata/fields (SELECT with options), GraphQL /metadata for views (createCoreView). Unauthenticated calls return 403/UNAUTHENTICATED.
- The CLI has `workspace:generate-api-key` (found in the command list). Its arguments are unknown and it needs an existing workspace.

# Decisions and failed approaches
- Local .env (gitignored, random values) exists. Never read it.
- Unauthenticated GraphQL introspection fails. Container CLI output is very noisy; filter it.

# Git state
1 commit on main, nothing pushed.

# How to run tests
Not written yet.

# Exact next step
Create a workspace and an API key, export TWENTY_API_KEY in the shell, then verify the field and view API shapes with curl before writing scripts/add_fields.py.

# Do not touch
.env
