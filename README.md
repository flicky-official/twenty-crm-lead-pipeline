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
Read-only API shapes are verified (see `docs/API_SHAPES.md`). The write calls (`--apply`) and the n8n workflow have not been run against a live instance.
