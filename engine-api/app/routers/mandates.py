"""Mandate endpoints: the front-end contract (list / PUT / DELETE documents) plus the published v1
endpoints that use the domain logic (status, plan, gate approval, integrations, documents)."""

from __future__ import annotations

import copy
from datetime import date
from typing import Annotated, Literal

from fastapi import APIRouter, Body, Depends, Header, HTTPException, Path, Query, Response, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy.orm.exc import StaleDataError

from .. import repository as repo
from ..auth import Principal, require
from ..config import Settings, get_settings
from ..db import get_session
from ..deps import get_mapping, get_today
from ..domain.planning import stage_of, stamp
from ..domain.planning import status as mandate_status
from ..domain.stages import CONNECTORS, INTEGRATION_LABELS, INTEGRATION_STATUSES, LIVE_STAGE, STAGES
from ..domain.views import partner_status, plan_view
from ..mpower.mapping import Mapping
from ..schemas import (
    DOC_STATUSES,
    ID_PATTERN,
    DocumentUpdate,
    GateApproval,
    GateApproved,
    IntegrationUpdate,
    MandateCreate,
    MandateDoc,
    PartnerStatus,
)

router = APIRouter(prefix="/v1", tags=["Mandates"])

MandateId = Annotated[str, Path(pattern=ID_PATTERN, description="Mandate id (letters, digits, hyphens)")]
IfMatch = Annotated[str | None, Header(alias="If-Match", description="Expected _version (optimistic concurrency)")]
DbSession = Annotated[Session, Depends(get_session)]
DOC_KINDS = ("brief", "plan", "proj", "dd", "term", "agree", "sla", "spec", "iac", "setup", "trans", "comms", "update")


# ---------------------------------------------------------------- helpers
def _load(s: Session, mandate_id: str, p: Principal | None = None):
    row = repo.get_mandate(s, mandate_id)
    if row is None or (p is not None and not p.can_see({"partner": row.partner})):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Mandate not found")  # 404, not 403: no enumeration
    return row


def _conflict(current: int | None, *, gone: bool = False) -> HTTPException:
    if gone:
        return HTTPException(status.HTTP_409_CONFLICT, "The mandate no longer exists; reload")
    headers = {"ETag": f'"{current}"'} if current is not None else None
    return HTTPException(
        status.HTTP_409_CONFLICT, "The mandate was changed by someone else; reload and try again", headers=headers
    )


def _saved(row, response: Response) -> dict:
    response.headers["ETag"] = f'"{row.version}"'
    return repo.to_api(row)


def _audit_entry(p: Principal, text: str, tz: str) -> dict:
    return {"at": stamp(tz), "a": text, "by": p.subject, "byName": p.name}


def _commit_or_409(s: Session) -> None:
    try:
        s.commit()
    except StaleDataError:
        s.rollback()
        raise _conflict(None) from None


def _matches(doc: dict, today: date, stage: int | None, st: str | None, partner: str | None) -> bool:
    if partner and str(doc.get("partner") or "").casefold() != partner.casefold():
        return False
    if stage and stage_of(doc) + 1 != stage:
        return False
    if st:
        s = mandate_status(doc, today)
        live = stage_of(doc) >= LIVE_STAGE
        actual = "live" if live else "behind_plan" if s.late else "ready_for_gate" if s.ready else "on_track"
        if actual != st:
            return False
    return True


# ---------------------------------------------------------------- list / read
@router.get("/mandates", summary="List mandates (full documents; partner callers get partner-safe status)")
def list_mandates(
    s: DbSession,
    p: Principal = Depends(require("onboarding.read", "portal.read")),
    today: date = Depends(get_today),
    partner: str | None = Query(None, max_length=300),
    stage: int | None = Query(None, ge=1, le=7, description="1-based stage"),
    status_: Literal["on_track", "behind_plan", "ready_for_gate", "live"] | None = Query(None, alias="status"),
) -> list[dict]:
    docs = [repo.to_api(r) for r in repo.list_mandates(s)]
    docs = [d for d in docs if p.can_see(d) and _matches(d, today, stage, status_, partner)]
    if p.is_partner_only:
        return [partner_status(d, today) for d in docs]
    return docs


@router.get("/mandates/{mandate_id}", summary="Full mandate record (internal)")
def get_mandate(
    mandate_id: MandateId, s: DbSession, response: Response, p: Principal = Depends(require("onboarding.read"))
) -> dict:
    return _saved(_load(s, mandate_id), response)


@router.get(
    "/mandates/{mandate_id}/status",
    response_model=PartnerStatus,
    summary="Partner-safe progress summary (no margin, revenue or notes)",
)
def get_status(
    mandate_id: MandateId,
    s: DbSession,
    today: date = Depends(get_today),
    p: Principal = Depends(require("portal.read", "onboarding.read")),
) -> dict:
    return partner_status(repo.to_api(_load(s, mandate_id, p)), today)


@router.get("/mandates/{mandate_id}/plan", summary="Stage dates, critical path, float and projected go-live")
def get_plan(
    mandate_id: MandateId, s: DbSession, today: date = Depends(get_today), p: Principal = Depends(require("onboarding.read"))
) -> dict:
    return plan_view(repo.to_api(_load(s, mandate_id)), today)


# ---------------------------------------------------------------- create / upsert / delete
@router.post("/mandates", status_code=201, summary="Create a mandate from intake (published v1 shape)")
def create_mandate(
    body: MandateCreate,
    s: DbSession,
    response: Response,
    settings: Settings = Depends(get_settings),
    p: Principal = Depends(require("onboarding.write")),
) -> dict:
    from ..mpower.sync import _slug  # same id rules as MPOWER-created mandates

    taken = {r.id for r in repo.list_mandates(s)}
    new_id = _slug(body.name, taken)
    doc = {
        "name": body.name.strip(),
        "partner": (body.partner or "").strip() or None,
        "contact": "",
        "loc": body.location or "",
        "lic": body.licensee or "",
        "type": body.type,
        "plat": body.platform or "",
        "fua": body.fuaMillions,
        "bps": body.marginBps,
        "goLive": body.targetGoLive,
        "stage": 0,
        "owner": p.name if not p.dev else "",
        "notes": "",
        "checks": {"0": [1, 0, 0]},
        "approvals": {},
        "docs": {"brief": 3},
        "integ": {},
        "audit": [_audit_entry(p, "Mandate created via API intake", settings.app_timezone)],
    }
    if body.sourceText:
        doc["sourceText"] = body.sourceText
    row, _ = repo.save_mandate(s, new_id, doc, actor=p.name, detail="POST /v1/mandates")
    s.commit()
    return _saved(row, response)


@router.put(
    "/mandates/{mandate_id}",
    summary="Create or replace a mandate document (front-end contract)",
    responses={409: {"description": "If-Match does not match the current _version"}},
)
def put_mandate(
    mandate_id: MandateId,
    body: MandateDoc,
    s: DbSession,
    response: Response,
    if_match: IfMatch = None,
    mapping: Mapping = Depends(get_mapping),
    p: Principal = Depends(require("onboarding.write")),
) -> dict:
    doc = body.model_dump(exclude_unset=True)
    existing = repo.get_mandate(s, mandate_id)
    protected: list[str] = []
    if existing is not None and existing.mpower_id:
        # MPOWER is the source of truth for pipeline and revenue fields on linked mandates.
        old = existing.doc or {}
        for k in mapping.owned_fields:
            if (doc.get(k) or None) != (old.get(k) or None):
                protected.append(k)
                if k in old:
                    doc[k] = copy.deepcopy(old[k])
                else:
                    doc.pop(k, None)
        doc["mpower"] = copy.deepcopy(old.get("mpower"))
    else:
        doc.pop("mpower", None)  # links are only made by the MPOWER sync
    old_doc = (existing.doc or {}) if existing else {}
    changed = sorted(k for k in set(doc) | set(old_doc) if k != "audit" and doc.get(k) != old_doc.get(k))
    try:
        row, _ = repo.save_mandate(
            s,
            mandate_id,
            doc,
            actor=p.name,
            expected_version=repo.parse_if_match(if_match),
            detail="changed: " + ", ".join(changed) if changed else "no field changes",
        )
        s.commit()
    except repo.VersionConflictError as e:
        s.rollback()
        raise _conflict(e.current, gone=e.current is None) from None
    except StaleDataError:
        s.rollback()
        raise _conflict(None) from None
    if protected:
        response.headers["X-MPOWER-Owned-Fields-Kept"] = ",".join(protected)
    return _saved(row, response)


@router.delete("/mandates/{mandate_id}", status_code=204, summary="Delete a mandate")
def delete_mandate(
    mandate_id: MandateId, s: DbSession, if_match: IfMatch = None, p: Principal = Depends(require("onboarding.write"))
) -> Response:
    try:
        found = repo.delete_mandate(s, mandate_id, actor=p.name, expected_version=repo.parse_if_match(if_match))
    except repo.VersionConflictError as e:
        raise _conflict(e.current) from None
    if not found:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Mandate not found")
    s.commit()
    return Response(status_code=204)


# ---------------------------------------------------------------- workflow actions
@router.post(
    "/mandates/{mandate_id}/gates/{stage}/approve",
    tags=["Gates"],
    response_model=GateApproved,
    summary="Approve the current gate (stage is 1-based, 1..6)",
    responses={409: {"description": "Not the current stage, or checklist incomplete"}},
)
def approve_gate(
    mandate_id: MandateId,
    stage: Annotated[int, Path(ge=1, le=6)],
    s: DbSession,
    response: Response,
    body: GateApproval | None = Body(None),
    if_match: IfMatch = None,
    today: date = Depends(get_today),
    settings: Settings = Depends(get_settings),
    p: Principal = Depends(require("gates.approve")),
):
    row = _load(s, mandate_id)
    expected = repo.parse_if_match(if_match)
    if expected is not None and expected != row.version:
        raise _conflict(row.version)
    doc = copy.deepcopy(row.doc or {})
    cur = stage_of(doc)
    if cur >= LIVE_STAGE or cur + 1 != stage:
        return JSONResponse(
            status_code=409,
            content={
                "error": "not_current_stage",
                "message": f"The current stage is {cur + 1} ({STAGES[cur].name})",
                "outstanding": [],
            },
        )
    st = mandate_status(doc, today)
    if not st.ready:
        return JSONResponse(
            status_code=409,
            content={
                "error": "gate_not_ready",
                "message": f"{STAGES[cur].gate}: checklist incomplete",
                "outstanding": st.outstanding,
            },
        )
    gate = STAGES[cur].gate
    approval = {"at": stamp(settings.app_timezone), "by": p.subject, "byName": p.name}
    if body and body.note:
        approval["note"] = body.note
    if body and body.evidenceDocumentIds:
        approval["evidenceDocumentIds"] = body.evidenceDocumentIds
    doc["approvals"] = {**(doc.get("approvals") or {}), str(cur): approval}
    doc["stage"] = cur + 1
    doc["audit"] = [*(doc.get("audit") or []), _audit_entry(p, "Gate approved: " + gate, settings.app_timezone)][-80:]
    row, _ = repo.save_mandate(
        s, mandate_id, doc, actor=p.name, expected_version=row.version, action="gate.approved", detail=gate
    )
    _commit_or_409(s)
    response.headers["ETag"] = f'"{row.version}"'
    return {"approved": gate, "newStage": cur + 2, "mandate": repo.to_api(row)}


@router.put(
    "/mandates/{mandate_id}/integrations/{system}",
    tags=["Integrations"],
    summary="Update an integration status (platform, RE and feed connectors)",
)
def put_integration(
    mandate_id: MandateId,
    system: Literal[tuple(CONNECTORS)],  # type: ignore[valid-type]
    body: IntegrationUpdate,
    s: DbSession,
    response: Response,
    settings: Settings = Depends(get_settings),
    p: Principal = Depends(require("integrations.write")),
) -> dict:
    row = _load(s, mandate_id)
    doc = copy.deepcopy(row.doc or {})
    idx = INTEGRATION_STATUSES.index(body.status)
    doc["integ"] = {**(doc.get("integ") or {}), system: idx}  # the beta stores the status index
    refs = dict(doc.get("integRefs") or {})
    refs[system] = {
        k: v
        for k, v in {
            "detail": body.detail,
            "externalRef": body.externalRef,
            "at": stamp(settings.app_timezone),
            "by": p.name,
        }.items()
        if v
    }
    doc["integRefs"] = refs
    text = f"Integration {system}: {INTEGRATION_LABELS[idx]}" + (f" ({body.detail})" if body.detail else "")
    doc["audit"] = [*(doc.get("audit") or []), _audit_entry(p, text, settings.app_timezone)][-80:]
    row, _ = repo.save_mandate(
        s, mandate_id, doc, actor=p.name, expected_version=row.version, action="integration.status_changed", detail=text
    )
    _commit_or_409(s)
    return _saved(row, response)


@router.patch("/mandates/{mandate_id}/documents/{kind}", tags=["Documents"], summary="Update a document's status")
def patch_document(
    mandate_id: MandateId,
    kind: Literal[DOC_KINDS],  # type: ignore[valid-type]
    body: DocumentUpdate,
    s: DbSession,
    response: Response,
    settings: Settings = Depends(get_settings),
    p: Principal = Depends(require("onboarding.write")),
) -> dict:
    row = _load(s, mandate_id)
    doc = copy.deepcopy(row.doc or {})
    idx = DOC_STATUSES.index(body.status)
    doc["docs"] = {**(doc.get("docs") or {}), kind: idx}
    text = f"Document {kind}: {body.status.replace('_', ' ')}"
    doc["audit"] = [*(doc.get("audit") or []), _audit_entry(p, text, settings.app_timezone)][-80:]
    row, _ = repo.save_mandate(
        s, mandate_id, doc, actor=p.name, expected_version=row.version, action="document.status_changed", detail=text
    )
    _commit_or_409(s)
    return _saved(row, response)
