# Twenty CRM lead pipeline

Idempotent, dry-run-by-default tooling that sets up a lead pipeline on a self-hosted Twenty CRM (v2.65.1), plus an n8n intake workflow.

## Setup
1. `cp .env.example .env` and replace every value (never commit `.env`).
2. `make up` starts Twenty, Postgres and Redis on loopback (Twenty at http://127.0.0.1:3010).
3. Sign up in the browser, then create an API key in Settings > APIs & Webhooks.
4. `export TWENTY_API_KEY=...` in your shell. Optionally `export TWENTY_BASE_URL=...`.

## Use
- `make dry-run` shows what would change. Nothing is written.
- `make apply` creates the Opportunity fields (leadSource, leadScore, lastContactedAt) and the "Lead Pipeline" kanban view. Re-running skips what exists.
- Import `workflows/lead_intake.n8n.json` into n8n. It needs `TWENTY_BASE_URL` and `TWENTY_API_KEY` as n8n environment variables.

## Test
`make test` and `make lint`.

## Status
Results from the local demo instance (Twenty v2.65.1 at 127.0.0.1:3010, 2026-12-20). See `docs/API_SHAPES.md` for shapes.

| Claim | Status | Evidence |
| --- | --- | --- |
| Read-only object/field REST shape | VERIFIED | `GET /rest/metadata/objects` returned 200 |
| `make apply` creates 3 Opportunity fields (SELECT with 4 options, NUMBER, DATE_TIME) | VERIFIED | Fields read back via the REST API with expected types |
| `make apply` creates a "Lead Pipeline" KANBAN view grouped by stage | VERIFIED | `getViews` shows one KANBAN view; `getViewGroups` shows exactly NEW, SCREENING, MEETING, PROPOSAL, CUSTOMER |
| Second `make apply` changes nothing | VERIFIED | Output was EXISTS for all 3 fields and the view; still one view |
| Setting a group-by field makes Twenty create the view groups itself | VERIFIED | The first version added them again and produced duplicates; fixed and re-tested |
| Kanban renders correctly in the browser | UNVERIFIED | Not looked at in the UI; `getViewFields` returned 0 fields for the view |
| n8n workflow works | UNVERIFIED | Never imported or run |
| GitHub CI passes | UNVERIFIED | Never pushed or run |
