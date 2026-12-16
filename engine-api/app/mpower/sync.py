"""MPOWER -> engine sync (and optional engine -> MPOWER write-back).

Source-of-truth rule
--------------------
* MPOWER owns pipeline and revenue fields (default: name, partner, lic, type, plat, fua, bps,
  goLive, owner — the `owned` section of mapping.yaml). Every sync overwrites them in the mandate
  document and records doc.mpower = {id, syncedAt, owned, forecastCategory, estimatedValue, ...}.
* The engine owns workflow fields (stage, checks, approvals, docs, models, trades, ddq, sign,
  transition, integ, notes, ...). The sync never touches them.
* New MPOWER opportunities create new mandates at stage 0 with the audit entry
  "Created from MPOWER opportunity".
* Write-back (MPOWER_WRITEBACK=true) pushes only engine-owned onboarding fields (stage number and
  name, gate status, last gate approved, projected go-live, onboarding URL).

Every run is recorded in `sync_runs`. Per-record errors are captured and never abort the run.
A dry run (MPOWER_DRY_RUN=true or ?dryRun=true) computes and reports the changes but writes
nothing to the engine database or to MPOWER.
"""

from __future__ import annotations

import copy
import logging
import re
from datetime import UTC, date, datetime, timedelta
from typing import Any

import httpx
from sqlalchemy import select
from sqlalchemy.orm.exc import StaleDataError

from .. import repository as repo
from ..config import Settings
from ..db import MandateRow, MpowerWritebackRow, SyncRunRow, session_scope, utcnow
from ..domain.planning import iso_d, projected_go_live, stage_of, stamp, status, today_in
from ..domain.stages import DEFAULT_TYPE, STAGES
from .client import DataverseClient, MpowerError, MsalTokenProvider
from .mapping import Mapping, MappingError
from .mock import ORG_URL as MOCK_ORG_URL
from .mock import shared_mock

log = logging.getLogger("engine.mpower.sync")

SYNC_ACTOR = "MPOWER sync"
_ROUTE_SUFFIX = re.compile(r"-(overview|plan|gates|documents|ddq|models|transition|trading|review|integrations|activity)$")
_MAX_CHANGES = 500


# ---------------------------------------------------------------- client factory
_token_provider: MsalTokenProvider | None = None


def mpower_available(settings: Settings) -> bool:
    return settings.mock_mpower or settings.mpower_configured


def build_client(settings: Settings, mapping: Mapping) -> DataverseClient:
    if settings.mock_mpower:
        return DataverseClient(
            MOCK_ORG_URL,
            lambda: "mock-token",
            api_version=mapping.api_version,
            transport=httpx.MockTransport(shared_mock()),
            sleep=lambda _s: None,
            max_retries=settings.mpower_max_retries,
        )
    if not settings.mpower_configured:
        raise MpowerError("MPOWER is not configured (see .env.example and docs/MPOWER_INTEGRATION.md)")
    global _token_provider
    if _token_provider is None:  # reuse MSAL's in-memory token cache across runs
        _token_provider = MsalTokenProvider(
            settings.mpower_tenant_id,
            settings.mpower_client_id,
            settings.mpower_org_url,  # type: ignore[arg-type]
            client_secret=settings.mpower_client_secret.get_secret_value() if settings.mpower_client_secret else None,
            cert_path=str(settings.mpower_cert_path) if settings.mpower_cert_path else None,
            cert_thumbprint=settings.mpower_cert_thumbprint,
        )
    return DataverseClient(
        settings.mpower_org_url,
        _token_provider,
        api_version=mapping.api_version,  # type: ignore[arg-type]
        timeout=settings.mpower_timeout_seconds,
        max_retries=settings.mpower_max_retries,
    )


# ---------------------------------------------------------------- helpers
def _safe_error(e: Exception) -> str:
    if isinstance(e, StaleDataError):
        return "Mandate was changed in the engine during the sync; it will be retried on the next run"
    if isinstance(e, (MpowerError, MappingError, ValueError)):
        return str(e)[:300]
    return f"{type(e).__name__}"  # unexpected errors: type only, details go to the server log


def _slug(name: str, taken: set[str]) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:40].strip("-") or "mandate"
    if _ROUTE_SUFFIX.search(base):
        base += "-m"  # the beta's URL router reads a trailing tab name as a tab
    cand, i = base, 2
    while cand in taken:
        cand, i = f"{base}-{i}", i + 1
    return cand


def onboarding_values(m: dict, today: date, base_url: str) -> dict[str, Any]:
    """Engine-owned values available for write-back (see `outbound` in mapping.yaml)."""
    st = stage_of(m)
    return {
        "stage_number": st + 1,
        "stage_name": STAGES[st].name,
        "gate_status": status(m, today).t,
        "last_gate_approved": STAGES[st - 1].gate if st > 0 else None,
        "projected_go_live": iso_d(projected_go_live(m, today)),
        "onboarding_url": f"{base_url.rstrip('/')}/#m-{m.get('id')}",
    }


def _mpower_meta(mapped, owned_fields: list[str], at: str) -> dict:
    md = mapped.metadata
    return {
        "id": mapped.mpower_id,
        "syncedAt": at,
        "owned": owned_fields,
        "forecastCategory": md.get("forecastCategory"),
        "estimatedValue": md.get("estimatedValue"),
        "state": md.get("state"),
        "salesStage": md.get("salesStage"),
        "closeDate": md.get("closeDate"),
    }


def _same(a: Any, b: Any) -> bool:
    """Equality that treats blank strings and None as the same (the UI stores '' for empty text)."""
    return (None if a == "" else a) == (None if b == "" else b)


def _fmt(v: Any) -> str:
    return "blank" if v in (None, "") else str(v)


# ---------------------------------------------------------------- one record
def apply_record(rec: dict, mapping: Mapping, settings: Settings, *, dry_run: bool, today: date) -> tuple[str, dict]:
    """Upsert one MPOWER record. Returns (action, change) where action is created | updated | unchanged."""
    mapped = mapping.to_engine(rec)
    keep_blank = {s.name for s in mapping.owned if s.keep_if_blank}
    now = stamp(settings.app_timezone)
    with session_scope() as s:
        row = repo.get_by_mpower_id(s, mapped.mpower_id)
        linked_now = False
        if row is None and mapping.match_unlinked_by_name:
            target = mapped.owned["name"].strip().casefold()
            matches = [
                r
                for r in s.scalars(select(MandateRow).where(MandateRow.mpower_id.is_(None)))
                if (r.name or "").strip().casefold() == target
            ]
            if len(matches) == 1:
                row, linked_now = matches[0], True
            elif len(matches) > 1:
                raise MappingError(f"{len(matches)} unlinked mandates are named {mapped.owned['name']!r}; link one manually")
        meta = _mpower_meta(mapped, mapping.owned_fields, now)

        if row is None:  # ---- create at stage 0
            taken = set(s.scalars(select(MandateRow.id)))
            new_id = _slug(mapped.owned["name"], taken)
            o = mapped.owned
            doc = {
                "name": o["name"],
                "partner": o.get("partner"),
                "contact": "",
                "loc": mapped.create_only.get("loc") or "",
                "lic": o.get("lic") or "",
                "type": o.get("type") or DEFAULT_TYPE,
                "plat": o.get("plat") or "",
                "fua": o.get("fua"),
                "bps": o.get("bps"),
                "goLive": o.get("goLive") or (today + timedelta(days=150)).isoformat(),  # beta intake default
                "stage": 0,
                "owner": o.get("owner") or "",
                "notes": "",
                "checks": {"0": [0, 0, 0]},
                "approvals": {},
                "docs": {},
                "integ": {},
                "audit": [{"at": now, "a": "Created from MPOWER opportunity", "by": None, "src": "mpower"}],
                "mpower": meta,
            }
            if not dry_run:
                repo.save_mandate(
                    s,
                    new_id,
                    doc,
                    actor=SYNC_ACTOR,
                    source="mpower-sync",
                    detail=f"Created from MPOWER opportunity {mapped.mpower_id}",
                )
                s.commit()
            return "created", {"action": "created", "mandateId": new_id, "mpowerId": mapped.mpower_id, "name": o["name"]}

        # ---- update MPOWER-owned fields only
        doc = copy.deepcopy(row.doc or {})
        diffs: dict[str, list] = {}
        for k, v in mapped.owned.items():
            if v is None and k in keep_blank:
                continue
            if not _same(doc.get(k), v):
                diffs[k] = [doc.get(k), v]
                doc[k] = v
        old_meta = doc.get("mpower") if isinstance(doc.get("mpower"), dict) else {}
        meta_changed = any(old_meta.get(k) != v for k, v in meta.items() if k != "syncedAt")
        if not diffs and not meta_changed and not linked_now:
            return "unchanged", {}
        doc["mpower"] = meta
        notes = []
        if linked_now:
            notes.append("Linked to MPOWER opportunity")
        if diffs:
            notes.append("Updated from MPOWER: " + "; ".join(f"{k} {_fmt(a)} → {_fmt(b)}" for k, (a, b) in diffs.items()))
        if notes:
            doc["audit"] = [*(doc.get("audit") or []), {"at": now, "a": ". ".join(notes), "by": None, "src": "mpower"}][-80:]
        change = {
            "action": "updated",
            "mandateId": row.id,
            "mpowerId": mapped.mpower_id,
            "name": doc.get("name"),
            "fields": diffs,
            "linked": linked_now,
        }
        if not dry_run:
            repo.save_mandate(
                s,
                row.id,
                doc,
                actor=SYNC_ACTOR,
                expected_version=row.version,
                action="mpower.updated",
                detail=". ".join(notes) or "MPOWER metadata refreshed",
                source="mpower-sync",
            )
            s.commit()
        return "updated", change


# ---------------------------------------------------------------- write-back
def write_back(
    client: DataverseClient, mapping: Mapping, settings: Settings, *, dry_run: bool, today: date, errors: list, changes: list
) -> int:
    if not mapping.outbound:
        return 0
    n = 0
    with session_scope() as s:
        rows = list(s.scalars(select(MandateRow).where(MandateRow.mpower_id.is_not(None))))
        for row in rows:
            try:
                body = mapping.to_mpower(onboarding_values(repo.to_api(row), today, settings.public_base_url))
                prev = s.get(MpowerWritebackRow, row.id)
                if prev and prev.body == body and prev.mpower_id == row.mpower_id:
                    continue
                if not dry_run:
                    client.patch(mapping.entity_set, row.mpower_id, body)  # type: ignore[arg-type]
                    if prev is None:
                        s.add(MpowerWritebackRow(mandate_id=row.id, mpower_id=row.mpower_id, body=body))
                    else:
                        prev.mpower_id, prev.body = row.mpower_id, body  # type: ignore[assignment]
                    repo.audit(s, row.id, SYNC_ACTOR, "mpower.writeback", str(sorted(body)), "mpower-sync")
                    s.commit()
                n += 1
                if len(changes) < _MAX_CHANGES:
                    changes.append(
                        {
                            "action": "would_write_back" if dry_run else "written_back",
                            "mandateId": row.id,
                            "mpowerId": row.mpower_id,
                            "body": body,
                        }
                    )
            except Exception as e:  # noqa: BLE001 - isolate per record
                s.rollback()
                log.warning("Write-back failed for %s: %s", row.id, type(e).__name__)
                errors.append({"stage": "writeback", "mandateId": row.id, "mpowerId": row.mpower_id, "error": _safe_error(e)})
    return n


# ---------------------------------------------------------------- the run
def _aware(d: datetime) -> datetime:
    return d if d.tzinfo else d.replace(tzinfo=UTC)


def run_sync(
    settings: Settings,
    mapping: Mapping,
    *,
    trigger: str = "manual",
    dry_run: bool | None = None,
    client: DataverseClient | None = None,
    today: date | None = None,
) -> dict:
    dry = settings.mpower_dry_run if dry_run is None else dry_run
    today = today or today_in(settings.app_timezone)
    with session_scope() as s:
        last = repo.latest_sync_run(s)
        if last and last.status == "running" and utcnow() - _aware(last.started_at) < timedelta(minutes=30):
            return {**(repo.sync_run_to_api(last) or {}), "skipped": True, "reason": "Another sync is already running"}
        run = SyncRunRow(trigger=trigger, dry_run=dry, status="running", errors=[], changes=[])
        s.add(run)
        s.commit()
        run_id = run.id

    errors: list[dict] = []
    changes: list[dict] = []
    counts = {"pulled": 0, "created": 0, "updated": 0, "unchanged": 0, "written_back": 0}
    final = "ok"
    own_client = client is None
    try:
        client = client or build_client(settings, mapping)
        records = list(client.iter_records(mapping.entity_set, mapping.query_params(), mapping.page_size))
        counts["pulled"] = len(records)
        for rec in records:
            try:
                action, change = apply_record(rec, mapping, settings, dry_run=dry, today=today)
                counts[action] += 1
                if change and len(changes) < _MAX_CHANGES:
                    changes.append(change)
            except Exception as e:  # noqa: BLE001 - one bad record never stops the run
                log.warning("Sync record failed (%s): %s", rec.get(mapping.primary_key), type(e).__name__)
                errors.append(
                    {"stage": "apply", "mpowerId": rec.get(mapping.primary_key), "name": rec.get("name"), "error": _safe_error(e)}
                )
        if settings.mpower_writeback:
            counts["written_back"] = write_back(
                client, mapping, settings, dry_run=dry, today=today, errors=errors, changes=changes
            )
        final = "partial" if errors else "ok"
    except Exception as e:  # noqa: BLE001 - pull failed: record it, don't crash the caller
        log.error("MPOWER sync failed: %s", _safe_error(e))
        errors.append({"stage": "pull", "error": _safe_error(e)})
        final = "failed"
    finally:
        if own_client and client is not None:
            client.close()
        with session_scope() as s:
            run = s.get(SyncRunRow, run_id)
            run.status = final
            run.finished_at = utcnow()
            run.pulled, run.created, run.updated = counts["pulled"], counts["created"], counts["updated"]
            run.unchanged, run.written_back = counts["unchanged"], counts["written_back"]
            run.errors, run.changes = errors, changes
            s.commit()
            result = repo.sync_run_to_api(run) or {}
    if client is not None:
        result["retries"] = client.retries
    log.info("MPOWER sync %s: %s", final, {k: v for k, v in result.items() if k not in ("errors", "changes")})
    return result
