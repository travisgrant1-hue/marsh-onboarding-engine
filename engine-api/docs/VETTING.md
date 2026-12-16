# Vetting checklist for Marsh reviewers

Tick each item. Commands assume the repository root and Python 3.12+ (tested on 3.13).

## 1. Build and test

- [ ] `pip install -r requirements-dev.txt`
- [ ] `ruff check . && ruff format --check .` — lint and formatting clean
- [ ] `pytest` — **116 tests pass** (16 Dec 2026). The 15 parity tests need Node.js 18+; without Node they are skipped.
- [ ] `python -m app.mpower.mapping --check` — field map valid; lists the placeholder columns
- [ ] `docker build -t onboarding-engine-api .` then `docker compose up` — dashboard at http://localhost:8000
- [ ] `curl -X POST localhost:8000/v1/sync/mpower` — mock sync creates 5 mandates (4 sample + 1 fictional)

What the tests cover:

| File | Tests | Covers |
|---|---|---|
| `tests/test_domain.py` | 29 | Plan dates, critical path and float, status, revenue, progress, time in stage, escalation, partner view, pipeline summary, CGT (today and 1 July 2027 reform) — expected values derived by hand |
| `tests/test_parity_js.py` | 15 | Runs the **beta's own JavaScript** (extracted from `web/index.html`) and the Python port on 172 mandates × 6 dates × 2 time zones and 300 CGT cases: results identical |
| `tests/test_mapping.py` | 12 | Field map, fallbacks, validation, custom column names without code change |
| `tests/test_client.py` | 9 | Paging (`@odata.nextLink`), OData headers, 429 + `Retry-After`, 5xx back-off, network errors, no retry on 4xx, host pinning, GUID validation, no tokens in logs |
| `tests/test_sync.py` | 12 | Create at stage 0, idempotency, MPOWER-owned vs engine-owned fields, blank handling, linking existing mandates, per-record error isolation, pull failure, dry run, write-back and its error isolation |
| `tests/test_api.py` | 30 | Front-end contract, `If-Match` 409s, validation, size limit, comments, intake, partner-safe status, plan, gate approve 409/200, integrations, documents, pipeline summary, owned-field protection, CRM push, health, headers, CORS, partner scoping, role checks, dev mode refused in prod |
| `tests/test_auth.py` | 9 | Entra token validation (signature, audience, issuer v1/v2, expiry, tenant), roles vs scopes, partner claim scoping |

## 2. Dependencies and licences

Runtime dependencies are pinned in `requirements.txt` (direct) and fully resolved in
[`sbom-pip-freeze.txt`](sbom-pip-freeze.txt) (all 36 packages, generated with `pip freeze` in a clean
environment). Licences ([`licences.md`](licences.md), generated with `pip-licenses`):

| Package | Version | Licence | Why |
|---|---|---|---|
| fastapi | 0.168.1 | MIT | Web framework |
| starlette | 1.7.0 | BSD-3-Clause | ASGI toolkit under FastAPI |
| uvicorn[standard] | 0.54.0 | BSD-3-Clause | ASGI server (+ uvloop MIT/Apache-2.0, httptools MIT, watchfiles MIT, websockets BSD-3-Clause) |
| pydantic / pydantic-core | 2.13.5 / 2.46.5 | MIT | Validation |
| pydantic-settings | 2.16.4 | MIT | Settings from environment (+ python-dotenv BSD-3-Clause) |
| SQLAlchemy | 2.1.10 | MIT | Database access |
| psycopg[binary] | 3.3.10 | **LGPL-3.0-only** | PostgreSQL driver — used unmodified as a dynamically loaded library; confirm acceptable with Marsh Legal (alternative: pg8000, BSD-3-Clause) |
| httpx | 0.29.0 | BSD-3-Clause | HTTP client for Dataverse |
| msal | 1.40.0 | MIT | Microsoft identity (+ requests Apache-2.0) |
| PyJWT[crypto] | 2.15.0 | MIT | Token validation |
| cryptography | 50.0.1 | Apache-2.0 OR BSD-3-Clause | Crypto for PyJWT / MSAL |
| PyYAML | 6.0.3 | MIT | Field map |
| tzdata | 2026.6 | Apache-2.0 | Time-zone data (Australia/Brisbane) |
| certifi | 2026.11.20 | MPL-2.0 | CA bundle (transitive) |
| opentelemetry-api | 1.46.1 | Apache-2.0 | Transitive (FastAPI) |

Development only: pytest (MIT), httpx2 (BSD-3-Clause, required by Starlette's test client), ruff (MIT),
pip-licenses (MIT). Front end: the beta is a single HTML file; it loads the Inter font from Google Fonts
(SIL Open Font Licence) and no other third-party code.

Regenerate: `pip-licenses --format=markdown --with-urls > docs/licences.md` and
`pip freeze > docs/sbom-pip-freeze.txt` in a clean virtual environment. For a CycloneDX SBOM, run
`pip install cyclonedx-bom && cyclonedx-py environment` (not included, to keep dependencies minimal).
CI (`.github/workflows/ci.yml`) produces both files as build artefacts on every run.

## 3. Code review pointers

- [ ] Start with `app/main.py` (wiring), then `app/domain/` (pure logic, no I/O), then `app/mpower/sync.py`.
- [ ] Source-of-truth rule: `owned` in `app/mpower/mapping.yaml`; enforced in `apply_record()` (sync) and `put_mandate()` (API).
- [ ] Security: `app/auth.py`; endpoint permissions are the `require(...)` dependencies in `app/routers/`.
- [ ] No secrets in the repository: `git grep -iE "secret|password"` shows only names, placeholders and the local compose password.
- [ ] Every write calls `repository.audit()` → `audit_events`.

## 4. Assumptions Marsh must confirm

1. **MPOWER column names** — every `mi_` column is a placeholder (`mi_fuamillions`, `mi_marginbps`, `mi_mandatetype`,
   `mi_platform`, `mi_licensee`, `mi_targetgolive`, `mi_partnerportalname`, `mi_productline` and the six write-back columns).
2. **Opportunity filter** that identifies managed-accounts mandates (placeholder: `mi_productline eq 'Managed accounts'`, open or won).
3. **Units**: FUA in $ millions and margin in bps in MPOWER (or a conversion).
4. **MPOWER org URL / region** (`crm6` = Australia assumed) and environment (production and sandbox).
5. **Write-back** wanted or not, and the Write privilege that implies.
6. **Partner identity**: Entra B2B guests with `portal.read`, and the partner claim (`extn.partnerName` assumed).
7. **App roles** on the engine's Entra app registration: the five permission names above.
8. **Time zone** for "today": Australia/Brisbane assumed (`APP_TIMEZONE`).
9. **Stage durations and stage probabilities** are planning assumptions from the beta, to be baselined in Q1 2027.
10. **Same-name linking** on the first sync (`match_unlinked_by_name: true`) is acceptable, or links are made manually.
11. **Azure landing zone**: subscription, networking (private endpoints), registry, naming and tagging policies.

## 5. Known limitations

- **Docker image not built in the build environment**: the egress policy there blocks Docker Hub, so
  `python:3.13-slim` could not be pulled. The runtime requirements were installed and the API run from a clean
  virtual environment instead; CI builds and smoke-tests the image.
- **Bicep not validated** against Azure (no Azure access from the build environment): run `az bicep build` and `what-if`.
- **No real MPOWER call has been made**; the connector is tested against the built-in Dataverse mock only.
- **Schema migrations**: tables are created on start-up. Add Alembic before the first schema change in production.
- **Rate limiting** is not in the app; put Azure API Management or Front Door in front.
- **Partner writes**: partners have read-only access (`portal.read`); adviser comments and model approvals from
  the portal would need a `portal.write` permission scoped like reads.
- **In-process scheduler** assumes one replica; use the Container Apps Job when scaling out (default in the Bicep).
- **Daylight-saving dates (fixed 16 Dec 2026):** the parity tests found that the beta shifted plan dates by a day in Sydney and Melbourne browsers when a stage crossed a daylight-saving change. The beta now uses calendar-day arithmetic; parity tests run in Brisbane, Perth, Sydney and Melbourne and all match.
- The published draft `openapi.json` in `web/` is shadowed by FastAPI's live `/openapi.json`; the
  generated spec is saved in `docs/openapi.json`.
- Comments are stored as sent (beta shape); no per-comment authorship enforcement yet.
