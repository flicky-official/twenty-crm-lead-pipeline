PASTE BLOCK
Goal: idempotent, dry-run-by-default tooling that sets up a lead pipeline on self-hosted Twenty CRM, plus an n8n workflow.
Works: stack runs; read-only API shapes verified live; scripts, workflow, tests (6 pass), Makefile, CI, README, LICENSE all written and committed.
Dry runs of both scripts against the live instance work (nothing written).
Not verified: the real writes (--apply) and the n8n workflow have never been run.
Next: run `make apply` when you approve writing to your instance, then check the Lead Pipeline kanban in the browser.
Never pushed.

# Goal
See paste block.

# Done (VERIFIED)
- Step 1: compose file, stack, /healthz 200 (990431a).
- API shapes: GET /rest/metadata/objects (200), GraphQL introspection of view/field inputs. Recorded in docs/API_SHAPES.md.
- Step 2: scripts/add_fields.py, create_views.py, twenty_client.py. Live dry runs OK.
- Steps 3-8: workflows/lead_intake.n8n.json, tests/test_scripts.py (`make test` 6 OK), Makefile (`make lint` rc=0), .github/workflows/ci.yml, README.md, LICENSE (MIT).
- Step 9 self-check: tests and lint pass; .env is gitignored.

# In progress
Nothing.

# Broken or unknown
- UNVERIFIED: POST /rest/metadata/fields write, createView/createViewGroup mutations (response fields), n8n workflow, CI run on GitHub.
- GET /rest/metadata/open-api did not return parseable JSON.
- Kanban view may need extra view fields to look right in the UI.

# Decisions and failed approaches
- getViews takes objectMetadataId as String, not UUID! (fixed).
- Stdlib-only Python; no new dependencies.
- Never read .env; key only from the TWENTY_API_KEY env var.

# Git state
main, local commits only, nothing pushed.

# How to run tests
`make test`, `make lint`.

# Exact next step
With approval, run `make apply` against the local instance, then fix any shape errors.

# Do not touch
.env

