"""Front-end config, meta, comments, pipeline summary, MPOWER sync and health endpoints."""

from __future__ import annotations

from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Query, status
from fastapi.responses import JSONResponse
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from .. import __version__
from .. import repository as repo
from ..auth import Principal, require
from ..config import Settings, get_settings
from ..db import SyncRunRow, get_session
from ..deps import get_mapping, get_today
from ..domain.views import pipeline_summary
from ..mpower.client import MpowerError
from ..mpower.mapping import Mapping
from ..mpower.sync import build_client, mpower_available, onboarding_values, run_sync
from ..schemas import ID_PATTERN, ApiConfig, CommentDoc, Meta

router = APIRouter()
DbSession = Annotated[Session, Depends(get_session)]


def auth_warnings(settings: Settings) -> list[str]:
    w = []
    if settings.auth_mode == "dev":
        w.append("AUTH_MODE=dev: authentication is DISABLED. Local development only; never expose this instance.")
    if settings.mock_mpower:
        w.append("MOCK_MPOWER=true: pipeline data comes from a built-in SAMPLE, not from MPOWER.")
    return w


# ---------------------------------------------------------------- front-end contract
@router.get(
    "/api-config.json",
    response_model=ApiConfig,
    tags=["Front end"],
    summary="Tells the web UI to run in API mode (no auth: needed before sign-in)",
)
def api_config(settings: Settings = Depends(get_settings)) -> ApiConfig:
    return ApiConfig(pollSeconds=settings.poll_seconds)


@router.get("/v1/meta", response_model=Meta, tags=["Front end"], summary="Data source, last MPOWER sync, mode")
def meta(
    s: DbSession,
    settings: Settings = Depends(get_settings),
    mapping: Mapping = Depends(get_mapping),
    p: Principal = Depends(require("onboarding.read", "portal.read")),
) -> Meta:
    last = repo.sync_run_to_api(repo.latest_sync_run(s))
    if last and p.is_partner_only:
        last = {k: last[k] for k in ("startedAt", "finishedAt", "status")}
    elif last:
        last.pop("changes", None)
    return Meta(
        lastSync=last,
        mpowerConfigured=settings.mpower_configured,
        mock=settings.mock_mpower,
        authMode=settings.auth_mode,
        warnings=auth_warnings(settings),
        writeback=settings.mpower_writeback,
        dryRun=settings.mpower_dry_run,
        syncIntervalMinutes=settings.sync_interval_minutes,
        ownedByMpower=mapping.owned_fields,
        version=__version__,
    )


@router.get("/v1/comments", tags=["Comments"], summary="List model-room comments")
def list_comments(s: DbSession, p: Principal = Depends(require("onboarding.read", "portal.read"))) -> list[dict]:
    comments = repo.list_comments(s)
    if p.is_partner_only:
        visible = {r.id for r in repo.list_mandates(s) if p.can_see({"partner": r.partner})}
        comments = [c for c in comments if c.get("mid") in visible]
    return comments


@router.put("/v1/comments/{comment_id}", tags=["Comments"], summary="Create or replace a comment")
def put_comment(
    comment_id: Annotated[str, Path(pattern=ID_PATTERN)],
    body: CommentDoc,
    s: DbSession,
    p: Principal = Depends(require("onboarding.write")),
) -> dict:
    out = repo.save_comment(s, comment_id, body.model_dump(exclude_unset=True))
    repo.audit(s, body.mid, p.name, "comment.saved", comment_id)
    s.commit()
    return out


# ---------------------------------------------------------------- pipeline
@router.get(
    "/v1/pipeline/summary",
    tags=["Pipeline"],
    summary="Pipeline count, FUA in flight, revenue once live, stage-weighted pipeline, revenue at risk",
)
def summary(
    s: DbSession,
    today: date = Depends(get_today),
    settings: Settings = Depends(get_settings),
    p: Principal = Depends(require("onboarding.read")),
) -> dict:
    docs = [repo.to_api(r) for r in repo.list_mandates(s)]
    out = pipeline_summary(docs, today)
    last = repo.sync_run_to_api(repo.latest_sync_run(s))
    out["source"] = {
        "system": "MPOWER" + (" (mock sample data)" if settings.mock_mpower else ""),
        "ownedByMpower": "pipeline and revenue fields (FUA, margin, go-live, type, partner)",
        "lastSync": {k: last[k] for k in ("id", "finishedAt", "status", "pulled", "created", "updated")} if last else None,
        "linkedToMpower": sum(1 for d in docs if (d.get("mpower") or {}).get("id")),
    }
    return out


# ---------------------------------------------------------------- MPOWER
@router.post("/v1/sync/mpower", tags=["MPOWER"], summary="Run an MPOWER sync now; returns the sync-run summary")
def sync_now(
    dryRun: bool | None = Query(None, description="Override MPOWER_DRY_RUN for this run"),  # noqa: N803
    settings: Settings = Depends(get_settings),
    mapping: Mapping = Depends(get_mapping),
    p: Principal = Depends(require("onboarding.write")),
) -> dict:
    if not mpower_available(settings):
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "MPOWER is not configured")
    result = run_sync(settings, mapping, trigger="manual", dry_run=dryRun)
    return result


@router.get("/v1/sync/runs", tags=["MPOWER"], summary="Recent sync runs (newest first)")
def sync_runs(
    s: DbSession, limit: int = Query(20, ge=1, le=200), p: Principal = Depends(require("onboarding.read"))
) -> list[dict]:
    rows = s.scalars(select(SyncRunRow).order_by(SyncRunRow.id.desc()).limit(limit))
    return [repo.sync_run_to_api(r) for r in rows]


@router.post(
    "/v1/crm/sync/{mandate_id}",
    tags=["MPOWER"],
    summary="Push one mandate's onboarding fields to its MPOWER opportunity (write-back)",
)
def crm_push(
    mandate_id: Annotated[str, Path(pattern=ID_PATTERN)],
    s: DbSession,
    dryRun: bool = Query(False),  # noqa: N803
    today: date = Depends(get_today),
    settings: Settings = Depends(get_settings),
    mapping: Mapping = Depends(get_mapping),
    p: Principal = Depends(require("onboarding.write")),
):
    row = repo.get_mandate(s, mandate_id)
    if row is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Mandate not found")
    if not row.mpower_id:
        return JSONResponse(
            status_code=409, content={"error": "not_linked", "message": "Mandate is not linked to an MPOWER opportunity"}
        )
    body = mapping.to_mpower(onboarding_values(repo.to_api(row), today, settings.public_base_url))
    if dryRun or settings.mpower_dry_run or not settings.mpower_writeback:
        return {
            "pushed": False,
            "reason": "dry run" if (dryRun or settings.mpower_dry_run) else "MPOWER_WRITEBACK is off",
            "mpowerId": row.mpower_id,
            "body": body,
        }
    if not mpower_available(settings):
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "MPOWER is not configured")
    client = build_client(settings, mapping)
    try:
        client.patch(mapping.entity_set, row.mpower_id, body)
    except MpowerError as e:
        raise HTTPException(status.HTTP_502_BAD_GATEWAY, str(e)) from None
    finally:
        client.close()
    repo.audit(s, row.id, p.name, "mpower.writeback", "manual push")
    s.commit()
    return {"pushed": True, "mpowerId": row.mpower_id, "body": body}


# ---------------------------------------------------------------- health
@router.get("/health/live", tags=["Health"], summary="Liveness: the process is up")
def live() -> dict:
    return {"status": "ok"}


@router.get("/health/ready", tags=["Health"], summary="Readiness: the database answers")
def ready(s: DbSession):
    try:
        s.execute(text("SELECT 1"))
    except Exception:  # noqa: BLE001
        return JSONResponse(status_code=503, content={"status": "unavailable", "database": "error"})
    return {"status": "ok", "database": "ok"}
