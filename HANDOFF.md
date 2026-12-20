PASTE BLOCK
Goal: idempotent, dry-run-by-default tooling that sets up a lead pipeline on self-hosted Twenty CRM, plus an n8n workflow.
Works: stack runs; read-only API shapes verified live; scripts, workflow, tests (6 pass), Makefile, CI, README, LICENSE all written and committed.
Dry runs of both scripts against the live instance work (nothing written).
Applied to the local demo instance: 3 fields and the Lead Pipeline kanban exist; a second apply changed nothing (VERIFIED via API).
n8n 2.48.8 runs in compose (127.0.0.1:5680); workflows/enquiry-to-twenty.json imported and published; valid, duplicate, honeypot and invalid-email cases all behaved correctly (VERIFIED, README table).
Not verified: kanban look in the browser (view has 0 view fields), concurrent duplicates, GitHub CI.
Next: open the kanban in the browser and check it.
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
- UNVERIFIED: kanban look in UI (getViewFields = 0), n8n workflow, CI run on GitHub.
- VERIFIED writes: field create, createView, idempotent re-run. Real result in README claims table.
- GET /rest/metadata/open-api did not return parseable JSON.
- Kanban view may need extra view fields to look right in the UI.

# Decisions and failed approaches
- getViews takes objectMetadataId as String, not UUID! (fixed).
- Setting mainGroupByFieldMetadataId makes Twenty create the groups; adding them again duplicated them. Deleted the bad view (deleteView) and fixed the script.
- Stdlib-only Python; no new dependencies.
- Never read .env; key only from the TWENTY_API_KEY env var.
- Compose now needs TWENTY_API_KEY exported in the shell for any `docker compose` command (n8n service requires it).
- Test person ada.test@example.com was created in the demo Twenty by the duplicate test.
- n8n CLI: import:workflow then publish:workflow --id=enquiryToTwenty1 worked; no API key used.

# Git state
main, local commits only, nothing pushed.

# How to run tests
`make test`, `make lint`.

# Exact next step
Open http://127.0.0.1:3010, Opportunities, Lead Pipeline view, and check it looks right.

# Do not touch
.env

