![License: MIT](https://img.shields.io/badge/license-MIT-6fe3f5?style=flat-square&labelColor=101318)

# Twenty CRM lead pipeline

Idempotent, dry-run-by-default tooling that sets up a lead pipeline on a self-hosted Twenty CRM (v2.65.1), plus an n8n intake workflow.

## Setup
1. `cp .env.example .env` and replace every value (never commit `.env`).
2. `make up` starts Twenty, Postgres and Redis on loopback (Twenty at http://127.0.0.1:3010).
3. Sign up in the browser, then create an API key in Settings > APIs & Webhooks.
4. `export TWENTY_API_KEY=...` in your shell. Optionally `export TWENTY_BASE_URL=...`.

## Use
- `make dry-run` shows what would change. Nothing is written.
- `make apply` creates:
  - Opportunity fields `leadSource`, `leadScore`, `lastContactedAt` and the "Lead Pipeline" kanban view (grouped by stage).
  - People fields `leadStatus` (NEW, CONTACTED, FOLLOW_UP_DUE, CONSULTATION_BOOKED, CLIENT, NOT_INTERESTED, DO_NOT_CONTACT), `nextFollowUp` (date) and `marketingOptIn` (boolean, default false).
  - A "Marketing list" table view on People that excludes `DO_NOT_CONTACT`.

  Re-running skips what already exists.
- n8n runs in compose on http://127.0.0.1:5680. `TWENTY_API_KEY` must be exported in your shell before `docker compose up`; it is passed through as an environment variable and never written to a file. n8n reaches Twenty at `http://server:3000`.
- Import and publish the enquiry workflow (no API key needed):
  `docker compose exec -T n8n n8n import:workflow --input=/workflows/enquiry-to-twenty.json`, then
  `docker compose exec -T n8n n8n publish:workflow --id=enquiryToTwenty1`.
- Send an enquiry: `curl -X POST -H 'Content-Type: application/json' -d '{"name":"Ada Lovelace","email":"ada@example.com"}' http://127.0.0.1:5680/webhook/enquiry`. A non-empty `website` field is treated as a honeypot. New people get `leadStatus` NEW, and `marketingOptIn` is set to true only when the form sends `"marketing":"yes"` (case-insensitive, exact); anything else leaves it false.

![Architecture](docs/architecture.svg)

## Test
`make test` and `make lint`.

## Status
Results from a local demo instance (Twenty v2.65.1 at 127.0.0.1:3010), checked on 2026-12-20. See `docs/API_SHAPES.md` for shapes.

| Claim | Status | Evidence |
| --- | --- | --- |
| Read-only object/field REST shape | VERIFIED | `GET /rest/metadata/objects` returned 200 |
| `make apply` creates 3 Opportunity fields (SELECT with 4 options, NUMBER, DATE_TIME) | VERIFIED | Fields read back via the REST API with expected types |
| `make apply` creates a "Lead Pipeline" KANBAN view grouped by stage | VERIFIED | `getViews` shows one KANBAN view; `getViewGroups` shows exactly NEW, SCREENING, MEETING, PROPOSAL, CUSTOMER |
| Second `make apply` changes nothing | VERIFIED | Output was EXISTS for all 3 fields and the view; still one view |
| Setting a group-by field makes Twenty create the view groups itself | VERIFIED | The first version added them again and produced duplicates; fixed and re-tested |
| Kanban renders correctly in the browser | VERIFIED | Checked visually in the browser: 5 columns with cards. The cards are Twenty's built-in sample data, not records created by these scripts |
| `make apply` creates People fields `leadStatus` (SELECT, 7 options, default NEW), `nextFollowUp` (DATE), `marketingOptIn` (BOOLEAN, default false) | VERIFIED | Read back via `GET /rest/metadata/objects`: types, option order and defaults as specified |
| `make apply` creates a "Marketing list" TABLE view on People with filter `leadStatus IS_NOT ["DO_NOT_CONTACT"]` | VERIFIED | `getViews` lists one view; `getViewFilters` returns operand `IS_NOT` and value `["DO_NOT_CONTACT"]` |
| Second `make apply` (after adding People fields and view) changes nothing | VERIFIED | Output was EXISTS for all 6 fields and both views; still one Marketing list view |
| "Marketing list" hides DO_NOT_CONTACT people in the browser | UNVERIFIED | Filter is stored correctly; not checked visually and no DO_NOT_CONTACT person was created |
| n8n 2.48.8 runs in compose on 127.0.0.1:5680 | VERIFIED | `/healthz` returned 200; image tag exists (manifest found) |
| `workflows/enquiry-to-twenty.json` imports and publishes via the container CLI (no API key) | VERIFIED | `import:workflow` and `publish:workflow` both exited 0 |
| Valid enquiry creates a person | VERIFIED | Response `{"ok":true,"created":true}` (HTTP 200); Twenty has 1 person with that email |
| Duplicate enquiry (same email, different case) creates no second person | VERIFIED | Response `{"ok":true,"duplicate":true}` (HTTP 200); Twenty still has exactly 1 person with that email |
| Honeypot hit is dropped | VERIFIED | HTTP 200 `{"ok":true}`; Twenty has 0 people with that email |
| Invalid email is rejected | VERIFIED | HTTP 400 `{"ok":false,"error":"invalid email"}`; nothing created |
| Enquiry with `"marketing":"yes"` sets `marketingOptIn` true; no field, or "YES please", leaves it false; `leadStatus` is NEW | VERIFIED | Read back from the Twenty REST API after re-importing the workflow: (true, NEW), (false, NEW), (false, NEW) |
| Duplicate check is safe under two simultaneous requests | UNVERIFIED | Lookup then create is not atomic; only sequential requests were tested |
| Old `lead_intake.n8n.json` works | UNVERIFIED | Superseded by the enquiry workflow; not run |
| GitHub CI passes | UNVERIFIED | The workflow file has not been run on GitHub yet; the same commands pass locally via `make test` and `make lint` |
