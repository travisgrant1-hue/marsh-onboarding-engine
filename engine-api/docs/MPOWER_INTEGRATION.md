# Connecting the engine to MPOWER — guide for Marsh IT

MPOWER is Marsh's badged and customised Microsoft 365 / Dynamics 365 CRM. The engine talks to it through
the standard **Dataverse Web API v9.2** (OData REST) as a non-interactive **application user**. Nothing is
installed in MPOWER; no plug-ins or solution changes are needed unless Marsh decides to add custom columns
for write-back (step 4).

Until these steps are complete the engine runs against a built-in mock (`MOCK_MPOWER=true`) with sample data.

## 1. Entra ID app registration (Marsh tenant)

1. Entra admin centre → App registrations → **New registration**: name `Onboarding Engine – MPOWER connector`,
   single tenant, no redirect URI.
2. Certificates & secrets: upload a **certificate** (preferred) or create a client secret with a short expiry.
   Store it in the engine's Key Vault (`mpower-client-secret`), never in code or files.
3. API permissions: **none required** for client credentials against Dataverse — access is governed by the
   Dataverse application user and its security role (step 2). Do not grant `user_impersonation`.
4. Record: tenant id, client (application) id. The scope the engine requests is `https://{org}.crm6.dynamics.com/.default`
   (`crm6` = Australia region; confirm MPOWER's actual org URL).

## 2. Dataverse application user and least-privilege security role

1. Power Platform admin centre → Environments → *MPOWER environment* → Settings → Users + permissions →
   **Application users** → New app user → select the app registration and the business unit.
2. Create a custom security role `Onboarding Engine Integration` (copy nothing; start empty):

   | Table | Create | Read | Write | Delete | Append | Append To | Scope |
   |---|---|---|---|---|---|---|---|
   | Opportunity | – | ✓ | ✓ *only if write-back is approved* | – | – | – | Business unit (or Organisation, as Marsh decides) |
   | Account | – | ✓ | – | – | – | – | same |
   | User (systemuser) | – | ✓ | – | – | – | – | same — to read the owner's name |

   If write-back is not approved, grant **Read only**. Consider column security profiles if `mi_` revenue
   columns are sensitive.
3. Assign only that role to the application user.

## 3. Field-mapping workshop (half a day, MPOWER team + Group Onboarding)

Open `app/mpower/mapping.yaml` together. For each line agree the real **logical name**, data type and,
for choices, the labels. The engine needs no code change — only this file.

| Engine field | Default column | Decide |
|---|---|---|
| name | `name` | Is the opportunity name the adviser group's name? (If it carries a suffix, use a dedicated column.) |
| partner | `mi_partnerportalname` → parent account name | Which organisation a partner logs in as (drives partner access). |
| lic | `mi_licensee` | Licensee name or lookup? |
| type | `mi_mandatetype` (choice) | Labels must be exactly: Bespoke SMA · Bespoke SMA via MDA · Off-the-shelf SMA · IMA · Wholesale IMA. |
| plat | `mi_platform` (choice) | |
| fua | `mi_fuamillions` | **Units must be $ millions.** If MPOWER stores dollars, add a column or agree a conversion. |
| bps | `mi_marginbps` | Basis points p.a. |
| goLive | `mi_targetgolive` → `estimatedclosedate` | Is close date a fair fallback for target go-live? |
| owner | `ownerid` (display name) | |
| filter | `statecode ne 2` and `mi_productline eq 'Managed accounts'` | **Which opportunities are managed-accounts mandates?** (product line, opportunity type, business unit …) |
| metadata | `estimatedvalue`, `actualvalue`, `msdyn_forecastcategory`, `stepname` | Shown for context only. |

Then run `python -m app.mpower.mapping --check` to validate the file and list remaining placeholders.

## 4. Write-back decision

Write-back is **off** by default (`MPOWER_WRITEBACK=false`). If Marsh wants onboarding progress visible in
MPOWER, the MPOWER team adds these columns to Opportunity (names are placeholders) and grants Write:

| Column | Type | Engine value |
|---|---|---|
| `mi_onboardingstage` | Whole number 1–7 | current stage |
| `mi_onboardingstagename` | Text (100) | e.g. "Commercials & contracts" |
| `mi_gatestatus` | Text (100) | e.g. "On plan", "19d behind plan", "Ready for gate" |
| `mi_lastgateapproved` | Text (100) | e.g. "DD sign-off" |
| `mi_projectedgolive` | Date only | target + slippage |
| `mi_onboardingurl` | URL | link to the mandate in the engine |

Only these engine-owned values are written; the engine never writes pipeline or revenue fields. A PATCH is
sent only when a value has changed. Alternative: leave write-back off and have Power Automate call
`GET /v1/mandates/{id}/plan` instead.

## 5. Test in a sandbox environment first

1. Ask for a **sandbox copy** of MPOWER (Power Platform admin centre → Copy environment, or a dedicated sandbox).
2. Configure the engine against the sandbox (`MOCK_MPOWER=false`, `MPOWER_ORG_URL`, `MPOWER_TENANT_ID`,
   `MPOWER_CLIENT_ID`, secret or certificate).
3. Run a **dry run**: `POST /v1/sync/mpower?dryRun=true` (or `python -m app.mpower.sync_job --dry-run`).
   Check `changes` and `errors` in the response: which opportunities would become mandates and with what values.
4. Run for real; check `/v1/sync/runs`, the dashboard and `/v1/pipeline/summary` against an MPOWER view of the same opportunities.
5. Change a value in MPOWER (e.g. FUA) and sync: the mandate updates and its audit trail shows "Updated from MPOWER: fua … → …".
6. If write-back is approved: enable it in the sandbox, approve a gate in the engine, sync, and check the
   opportunity's `mi_` columns.
7. Throttling: Dataverse service-protection limits return 429 with `Retry-After`; the client waits and
   retries (tested against the mock).

## 6. Go-live checklist

- [ ] App registration created; certificate (or secret) in Key Vault; expiry date diarised
- [ ] Application user with the least-privilege role only; write privilege only if write-back approved
- [ ] `mapping.yaml` agreed and `--check` shows no unagreed placeholders
- [ ] Opportunity filter agreed and returns the expected count in a dry run
- [ ] Units confirmed (FUA in $m, margin in bps)
- [ ] Sandbox dry run and real run reconciled with MPOWER
- [ ] First production sync run as a dry run, reviewed, then run for real
- [ ] Existing engine mandates linked (same-name linking on first sync, or manual), duplicates checked
- [ ] Schedule set (Container Apps Job every 15 minutes, or `SYNC_INTERVAL_MINUTES=15` with one replica)
- [ ] Alerts on `sync_runs.status = failed/partial` (Log Analytics query on the "MPOWER sync" log line)
- [ ] `MOCK_MPOWER=false` and `AUTH_MODE=entra` in production; `/v1/meta` shows no warnings
- [ ] Owner named for the connector and for the field map
