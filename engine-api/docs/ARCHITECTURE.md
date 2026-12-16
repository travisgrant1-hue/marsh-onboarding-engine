# Architecture

## In one picture

```mermaid
flowchart LR
    subgraph M365["Microsoft 365 / Dynamics 365 (Marsh tenant)"]
        MP["MPOWER CRM<br/>(Dataverse: opportunities, accounts)"]
        ENTRA["Microsoft Entra ID<br/>(staff + B2B partner guests)"]
        KV["Azure Key Vault<br/>(MPOWER secret, DB connection)"]
    end

    subgraph ENGINE["Group Onboarding Engine (Azure Container Apps, Australia East)"]
        API["Engine API<br/>FastAPI · /v1"]
        SYNC["MPOWER connector<br/>pull · upsert · write-back"]
        DB[("PostgreSQL<br/>mandates · comments<br/>sync_runs · audit_events")]
        WEB["Web UI<br/>(command centre + partner portal)"]
    end

    subgraph PARTNERS["Platforms and responsible entities"]
        PLAT["HUB24 · Netwealth · Expand<br/>Macquarie · BT Panorama"]
        RE["MIAL / platform RE"]
    end

    MP -- "opportunities (OData, MSAL client credentials)" --> SYNC
    SYNC -- "onboarding stage, gate status,<br/>projected go-live (optional write-back)" --> MP
    SYNC --> DB
    API <--> DB
    WEB -- "HTTPS + Entra bearer token" --> API
    ENTRA -. "tokens / JWKS" .-> API
    KV -. "secrets via managed identity" .-> ENGINE
    PLAT -- "PUT /integrations/{system}<br/>(connector status)" --> API
    RE -- "PUT /integrations/re" --> API
```

* **MPOWER** is the system of record for relationships, opportunities, pipeline and revenue.
* **The engine** is the system of record for the onboarding workflow: stages, checklists, gate approvals,
  documents, model design, transition and trades.
* **The web UI** is the beta front end, served by the API. When it finds `/api-config.json` it switches to
  API mode: it reads `/v1/mandates` every `pollSeconds` (15) and saves with `PUT /v1/mandates/{id}`.
* **Platforms and REs** report status through the integrations endpoint (API where offered; otherwise a
  connector that reads their files and calls the endpoint).

## Source of truth, field by field

| Field (mandate document) | Meaning | Owner | How it gets here | Sync behaviour |
|---|---|---|---|---|
| `name` | Mandate / adviser group name | **MPOWER** | opportunity `name` | Overwritten each sync (blank in MPOWER keeps the engine value) |
| `partner` | Partner organisation (drives partner portal access) | **MPOWER** | `mi_partnerportalname`, else parent account name | Overwritten |
| `lic` | Licensee | **MPOWER** | `mi_licensee` | Overwritten |
| `type` | Mandate type (5 values) | **MPOWER** | `mi_mandatetype` (choice label) | Overwritten; unknown values are a per-record error |
| `plat` | Platform | **MPOWER** | `mi_platform` (choice label) | Overwritten |
| `fua` | FUA, $m | **MPOWER** | `mi_fuamillions` | Overwritten (blank clears: "not recorded") |
| `bps` | Margin, bps | **MPOWER** | `mi_marginbps` | Overwritten |
| `goLive` | Target go-live | **MPOWER** | `mi_targetgolive`, else `estimatedclosedate` | Overwritten (blank keeps the engine value) |
| `owner` | Relationship owner | **MPOWER** | `ownerid` display name | Overwritten |
| `mpower` | Link and context: `id`, `syncedAt`, `owned`, `forecastCategory`, `estimatedValue`, `state`, `salesStage`, `closeDate` | **MPOWER** (read-only) | metadata columns | Replaced when anything changes |
| `loc` | Location | Engine (seeded from MPOWER) | account `address1_city` on create only | Never overwritten |
| `stage` | Current stage, 0–6 | **Engine** | gate approvals | Never touched by sync; written back as `mi_onboardingstage` (1–7) |
| `checks`, `approvals` | Checklists and gate approvals | **Engine** | users / `gates/{stage}/approve` | Never touched |
| `docs`, `sign` | Document status, e-signature | **Engine** | users / `documents/{kind}` | Never touched |
| `integ`, `integRefs` | Integration status per system | **Engine** | users / connectors | Never touched |
| `models`, `actual`, `asAt`, `trades`, `bench`, `tol` | Model design, holdings, rebalancing, benchmarks | **Engine** | users / platform feeds | Never touched |
| `ddq`, `transition`, `notes`, `contact`, `audit` | DDQ, CGT-aware transition, notes, partner contact, audit trail | **Engine** | users | Never touched (sync only appends an audit line) |
| derived: projected go-live, gate status, onboarding URL | | **Engine** | computed | Written back when `MPOWER_WRITEBACK=true` |

Rules enforced in code:

1. The sync only writes the `owned` fields, `mpower`, and an appended audit line (`app/mpower/sync.py`).
2. The API will not let a user change an MPOWER-owned field on a linked mandate: the stored value is kept and
   the response header `X-MPOWER-Owned-Fields-Kept` lists what was ignored (`app/routers/mandates.py`).
   The change belongs in MPOWER.
3. Write-back sends only engine-owned onboarding fields, never pipeline or revenue fields.
4. Which fields are owned is configured in `app/mpower/mapping.yaml`, not in code.

## Code map (read in this order; about 2,900 lines of Python in `app/`)

| File | What it does | Lines (approx.) |
|---|---|---|
| `app/main.py` | Wiring: settings, logging, DB, middleware (security headers, size limit, CORS), routers, static UI | 150 |
| `app/config.py` | All settings, from environment variables | 90 |
| `app/domain/stages.py` | Reference data from the beta (stages, durations, partner wording) | 115 |
| `app/domain/planning.py` | Plan engine, status, progress, revenue, time in stage, escalation | 210 |
| `app/domain/cgt.py` | CGT estimate, today's rules and the 1 July 2027 reform | 90 |
| `app/domain/views.py` | Partner status, plan view, pipeline summary | 160 |
| `app/db.py`, `app/repository.py` | Tables and data access (optimistic concurrency, audit) | 310 |
| `app/auth.py` | Entra ID token validation, permissions, partner scoping, dev mode | 140 |
| `app/routers/*.py` | HTTP endpoints | 560 |
| `app/mpower/*` | MPOWER client, field map, sync, mock, scheduler, one-shot job | 1,040 |

## Data model (storage)

| Table | Columns | Notes |
|---|---|---|
| `mandates` | `id` (pk), `mpower_id` (unique, nullable), `name`, `partner`, `stage`, `fua_m`, `margin_bps`, `target_go_live`, `updated_at`, `version`, `doc` (JSON) | `doc` is the full mandate document exactly as the beta stores it. The other columns are copies for indexing and queries. `version` drives optimistic concurrency (exposed as `_version`, `ETag`, `If-Match`) and is also enforced by the ORM (`UPDATE … WHERE version = ?`). |
| `comments` | `id`, `mandate_id`, `doc` (JSON), `updated_at` | Model-room feedback, beta shape. |
| `sync_runs` | `id`, `started_at`, `finished_at`, `status` (running/ok/partial/failed), `trigger`, `dry_run`, `pulled`, `created`, `updated`, `unchanged`, `written_back`, `errors` (JSON), `changes` (JSON) | One row per sync. |
| `mpower_writebacks` | `mandate_id`, `mpower_id`, `body` (JSON), `pushed_at` | Last values written to MPOWER, so unchanged values aren't re-sent and write-back never bumps a mandate's version. |
| `audit_events` | `id`, `at`, `mandate_id`, `actor`, `action`, `detail`, `source` | **Decision:** append-only, server-side audit for every write (API and sync). The document's own `audit` list (last 80, shown in the UI) is kept for the beta, but can be rewritten by any client with write access, so `audit_events` is the durable record. |

Why a JSON document plus a few columns rather than fully normalised tables: the beta's document shape is
still moving (models, trades, DDQ, transition were added this month). Storing it whole keeps the UI and API
in step without migrations, while the columns that matter for queries and MPOWER are typed and indexed. The
normalised entities in the design spec (section 9) are the target once the shape settles.

## Sync lifecycle

1. Acquire a token (MSAL, client credentials, cached) → `GET opportunities?$select&$filter&$expand` with
   `Prefer: odata.maxpagesize=500` and formatted values → follow `@odata.nextLink`.
2. Retries: 429 and 5xx with back-off, honouring `Retry-After` (Dataverse service-protection limits).
3. For each record: map (YAML) → find the mandate by `mpower_id` (or link an unlinked mandate with the
   same name, once) → create at stage 0, or update MPOWER-owned fields only → commit per record.
   A bad record is logged in `sync_runs.errors` and the run carries on.
4. Optional write-back: PATCH engine-owned onboarding fields where they changed since the last push.
5. The run is recorded in `sync_runs` and shown in `/v1/meta` and `/v1/pipeline/summary`.

Scheduling: `SYNC_INTERVAL_MINUTES` (0 = off in development; 15 in the production example) runs an in-process
loop; with more than one replica, use the scheduled Container Apps Job (`python -m app.mpower.sync_job`) that
`infra/azure/main.bicep` deploys by default. A guard prevents overlapping runs.

## Deploying to Azure

Prerequisites: an Azure subscription in Marsh's landing zone, an Azure Container Registry, the Entra app
registrations described in [MPOWER_INTEGRATION.md](MPOWER_INTEGRATION.md) and [SECURITY.md](SECURITY.md).

```bash
# 1. Build and push the image
az acr build -r <registry> -t onboarding-engine-api:1.0.0 .

# 2. Resource group in Australia East
az group create -n rg-onboarding-engine -l australiaeast

# 3. Copy and fill the parameters (no secrets in the file)
cp infra/azure/main.parameters.example.json infra/azure/main.parameters.json

# 4. Preview, then deploy; pass secrets from a secure store, not the command history
az deployment group what-if  -g rg-onboarding-engine -f infra/azure/main.bicep -p @infra/azure/main.parameters.json \
   -p postgresAdminPassword="$PG_PASSWORD" -p mpowerClientSecret="$MPOWER_SECRET"
az deployment group create   -g rg-onboarding-engine -f infra/azure/main.bicep -p @infra/azure/main.parameters.json \
   -p postgresAdminPassword="$PG_PASSWORD" -p mpowerClientSecret="$MPOWER_SECRET"

# 5. Grant the managed identity AcrPull on the registry (output: managedIdentityPrincipalId)
az role assignment create --assignee <principalId> --role AcrPull --scope <registry resource id>
```

The template creates: Log Analytics, a user-assigned managed identity, Key Vault (RBAC; secrets
`database-url` and `mpower-client-secret`), PostgreSQL Flexible Server 16, the Container Apps environment,
the API app (health probes on `/health/live` and `/health/ready`) and the scheduled sync job.
The Bicep was written without access to Azure from the build environment: run `az bicep build` and
`what-if` first. Private networking (VNet, private endpoints) should be added to match Marsh's landing zone.

Portability: the container runs anywhere that runs OCI images (Azure Container Apps, AKS, App Service for
Containers, another cloud). State lives only in the database; `docker compose up` reproduces the stack locally.
