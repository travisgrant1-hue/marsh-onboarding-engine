# Group Onboarding Engine API — Marsh Investments (Australia)

**In plain English:** this is the back end for the Group Onboarding Engine — the tool that takes a new
managed-accounts mandate from "yes" to its first funded dollar. It reads the pipeline (which adviser
groups, how much money, what margin, when they go live) straight from **MPOWER**, Marsh's Microsoft 365 /
Dynamics 365 CRM, so MPOWER stays the single source of truth for pipeline and revenue. The engine adds what
MPOWER doesn't do: the seven-stage onboarding workflow, gate approvals, a back-scheduled plan with a critical
path, revenue at risk from delays, and a partner-safe view for advisers. It is a standard web API that can
sit inside Marsh's Azure environment, can be read and checked by Marsh's technology team in about an hour,
and packs into a single container that can be saved and run in the cloud.

> Status: production-shaped pilot code, 16 December 2026. Not yet connected to the real MPOWER: a built-in
> **mock with sample data** stands in for it. Every `mi_` column name is a placeholder until agreed with the
> MPOWER team. See [docs/VETTING.md](docs/VETTING.md) for known limitations.

## What's in the box

| Part | Where |
|---|---|
| API (FastAPI, Pydantic v2, SQLAlchemy 2) | `app/` |
| Onboarding domain logic ported from the beta (plan, status, revenue, escalation, CGT) | `app/domain/` |
| MPOWER connector: Dataverse client, field map (YAML), sync, mock | `app/mpower/` |
| Web UI (the beta, served at `/`) | `web/` (copied by `scripts/sync_web.sh`) |
| Tests (pytest, incl. parity with the beta's own JavaScript) | `tests/` |
| Container, local stack, Azure (Bicep), CI | `Dockerfile`, `docker-compose.yml`, `infra/azure/`, `.github/workflows/ci.yml` |
| Documentation | `docs/` — [Architecture](docs/ARCHITECTURE.md), [MPOWER integration](docs/MPOWER_INTEGRATION.md), [Security](docs/SECURITY.md), [Vetting checklist](docs/VETTING.md), [OpenAPI](docs/openapi.json) |

## Quick start

### Option A — Docker (API + PostgreSQL)

```bash
docker compose up --build
```

### Option B — local Python (SQLite)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env            # AUTH_MODE=dev and MOCK_MPOWER=true for local use
uvicorn app.main:app --reload
```

Then:

* **Dashboard:** http://localhost:8000 — the beta front end, which switches to API mode when served here
  (`/api-config.json`).
* **API docs (Swagger):** http://localhost:8000/docs
* **Run a mock MPOWER sync:**

  ```bash
  curl -X POST http://localhost:8000/v1/sync/mpower           # creates 5 mandates from the sample
  curl http://localhost:8000/v1/mandates
  curl http://localhost:8000/v1/pipeline/summary
  curl -X POST "http://localhost:8000/v1/sync/mpower?dryRun=true"   # preview changes, write nothing
  ```

`AUTH_MODE=dev` turns authentication **off** and says so loudly in the logs and in `/v1/meta`. It is refused
when `APP_ENV=prod`.

### Tests and checks

```bash
pytest                                  # all tests; parity tests need Node.js (skipped otherwise)
ruff check . && ruff format --check .
python -m app.mpower.mapping --check    # validate the MPOWER field map and list placeholder columns
python scripts/export_openapi.py        # regenerate docs/openapi.json from the code
./scripts/sync_web.sh                   # refresh web/ from the beta
```

## Key endpoints

| Method | Path | Permission | Purpose |
|---|---|---|---|
| GET | `/api-config.json` | public | Tells the web UI to use the API |
| GET | `/v1/mandates` | onboarding.read / portal.read | All mandate documents (partners: own, partner-safe) |
| PUT / DELETE | `/v1/mandates/{id}` | onboarding.write | Save / delete a mandate; `If-Match: <_version>` → 409 on conflict |
| POST | `/v1/mandates` | onboarding.write | Create from intake (published v1 shape) |
| GET | `/v1/mandates/{id}/status` | portal.read | Partner-safe progress (no margin, revenue or notes) |
| GET | `/v1/mandates/{id}/plan` | onboarding.read | Stage dates, critical path, float, projected go-live |
| POST | `/v1/mandates/{id}/gates/{stage}/approve` | gates.approve | Approve the current gate (409 if checklist incomplete) |
| PUT | `/v1/mandates/{id}/integrations/{system}` | integrations.write | Platform / RE / feed connector status |
| PATCH | `/v1/mandates/{id}/documents/{kind}` | onboarding.write | Document status |
| GET | `/v1/pipeline/summary` | onboarding.read | FUA in flight, revenue once live, stage-weighted pipeline, revenue at risk |
| GET / PUT | `/v1/comments`, `/v1/comments/{id}` | read / write | Model-room comments |
| GET | `/v1/meta` | read | Source, last sync, mock / auth mode |
| POST | `/v1/sync/mpower` | onboarding.write | Run an MPOWER sync now |
| GET | `/v1/sync/runs` | onboarding.read | Sync history |
| POST | `/v1/crm/sync/{id}` | onboarding.write | Push one mandate's onboarding fields to MPOWER |
| GET | `/health/live`, `/health/ready` | public | Liveness, readiness (database check) |

Units: FUA in **$ millions**, margin in **basis points**, revenue in **$k p.a.** (FUA × bps / 10). Mandate
documents keep the beta's **0-based** `stage` (0–6); paths and summaries use **1-based** stage numbers (1–7).

## Licence

Proprietary — prepared for Marsh Investments; no licence granted. See [LICENCE](LICENCE).
