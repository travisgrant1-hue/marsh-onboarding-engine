# Security

## Data handled

| Data | Phase 0–2 (now) | Classification (proposed) |
|---|---|---|
| Mandate and process data: adviser group, partner, licensee, platform, FUA, margin, dates, stages, approvals, document status | Yes | Confidential (commercial) |
| Staff and partner contact names (relationship owner, partner contact) | Yes — business contact details only | Confidential |
| Model portfolio designs and adviser feedback | Yes (illustrative in the beta) | Confidential (Marsh IP) |
| CGT transition inputs | Illustrative portfolio-level examples only | Confidential |
| **Client-level personal information** (end investors, holdings, TFNs) | **No.** Not held until Phase 3, and then only via approved Marsh systems and a privacy impact assessment | — |

The engine is a system of engagement for onboarding, not a client record. Client personal information stays
in approved enterprise systems (design spec, section 9, "Data governance").

## Authentication and authorisation

* **Inbound:** Microsoft Entra ID bearer tokens on every `/v1` call. The API validates the signature against
  Entra's published keys (JWKS, `https://login.microsoftonline.com/{tenant}/discovery/v2.0/keys`), the
  audience, the issuer (v1 or v2 format for Marsh's tenant only), expiry and tenant id (`app/auth.py`).
* **Permissions** (app roles for services, delegated scopes for users): `onboarding.read`, `onboarding.write`,
  `gates.approve`, `integrations.write`, `portal.read`. Each endpoint declares what it needs.
* **Partners** (Entra B2B guests) hold only `portal.read`. They see only mandates whose `partner` equals the
  partner claim in their token, and only the partner-safe view (no margin, revenue, notes, checklists or other
  partners). Mandates of other partners return 404, not 403, so their existence isn't revealed.
  **Assumption to confirm with Marsh Identity:** the partner organisation's name is issued as a claim
  (default `extn.partnerName`, a directory extension attribute surfaced via optional claims or a claims-mapping
  policy). Configurable with `ENTRA_PARTNER_CLAIM`. An alternative is an Entra group per partner.
* **MPOWER-owned fields** cannot be changed through the API on linked mandates.
* **Dev mode** (`AUTH_MODE=dev`) disables authentication for local use only; it logs a banner, reports a
  warning in `/v1/meta`, and the app refuses to start with it when `APP_ENV=prod`.
* **Outbound to MPOWER:** OAuth 2.0 client credentials (MSAL) as a Dataverse application user with a
  least-privilege role ([MPOWER_INTEGRATION.md](MPOWER_INTEGRATION.md)). Certificate preferred over secret.

## Threat model (STRIDE summary)

| Threat | Example | Mitigation in this code | Further control (Marsh) |
|---|---|---|---|
| Spoofing | Forged or replayed token | JWKS signature, audience, issuer, tenant, expiry checks; 60 s leeway only | Conditional Access; short token lifetimes |
| Spoofing | Partner reads another partner's mandate | Claim-based row scoping; 404 for others; tests cover it | Claim issuance governed by Identity team |
| Tampering | Lost update when two people edit | Optimistic concurrency: `_version`/`ETag`/`If-Match` → 409; ORM version check | — |
| Tampering | User overrides FUA/margin that MPOWER owns | Owned fields kept server-side; header reports it | MPOWER audit |
| Tampering | Client rewrites the audit list in the document | Server-side append-only `audit_events` table | DB permissions: app user cannot delete audit rows (grant on deployment) |
| Repudiation | "I didn't approve that gate" | Approvals record subject id, name and time; `audit_events` | Log Analytics retention |
| Information disclosure | Secrets in logs or code | Secrets only from env / Key Vault; `SecretStr`; tokens never logged; httpx/MSAL debug logging suppressed; errors return type only | Key Vault access logs |
| Information disclosure | Token sent to a third party | `@odata.nextLink` must stay on the MPOWER host; HTTPS-only org URL | Egress restrictions |
| Information disclosure | Browser attacks on the UI | CSP, `X-Frame-Options: DENY`, `nosniff`, `Referrer-Policy: no-referrer`, HSTS in prod, `Cache-Control: no-store` on API | Front Door / WAF |
| Information disclosure | Cross-origin calls | CORS off by default; allow-list only (`CORS_ORIGINS`) | — |
| Denial of service | Large or abusive requests | 2 MB body limit; bounded field lengths; Dataverse retries capped with back-off | **Rate limiting** at Azure API Management or Front Door (not in the app) |
| Elevation of privilege | Read-only caller writes | Per-endpoint permission checks; tests cover 403s | Role assignment reviews |
| Injection | OData injection via ids | Record ids validated as GUIDs; filters come from config, not user input; SQL via SQLAlchemy parameters | — |

## Secrets

* Never in code, images or the repository. `.env.example` contains no real values; `.env` is git-ignored.
* Azure: Key Vault (RBAC), read by the app's user-assigned managed identity through Container Apps secret
  references (`infra/azure/main.bicep`): `database-url`, `mpower-client-secret`.
* Rotate the MPOWER credential before expiry; prefer a certificate. Consider Entra authentication for
  PostgreSQL to remove the database password altogether.

## Logging

* Structured lines to stdout, collected by Log Analytics. Logged: method, path, status, sync counts, record
  ids and error types. **Not logged:** tokens, secrets, request bodies, MPOWER record contents.
* Every write produces an `audit_events` row (actor, action, mandate, detail, source = api | mpower-sync).
* Sync runs, with per-record errors, are kept in `sync_runs`.

## AI and ASIC REP 798

This API contains **no AI model calls**. The beta's AI features (intake, clause review, feedback summaries)
run in the front end prototype. When AI is added server-side, ASIC Report 798 *Beware the gap: Governance
arrangements in the face of AI innovation* (October 2024) applies: keep an AI register, assess each use case's
risk, keep a human decision-maker for gates, log AI involvement (the audit model already carries an
`ai`/`aiAssisted` flag), test for accuracy and bias, and manage third-party model risk. The design spec's rule
stands: AI outputs are flagged and never sent externally without human approval.

## Reporting a vulnerability

Contact the engine's product owner in Wealth Distribution and Marsh's security team; do not raise details in
public channels.
