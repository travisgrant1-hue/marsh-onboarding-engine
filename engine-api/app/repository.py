"""Data access for mandates, comments, sync runs and the audit log.

All writes to a mandate go through `save_mandate`, which enforces optimistic concurrency
(the `version` column, exposed to clients as `_version` / ETag / If-Match), copies the
indexed columns out of the document and writes an append-only audit event.
"""

from __future__ import annotations

import copy
import re
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from .db import AuditEventRow, CommentRow, MandateRow, SyncRunRow
from .domain.planning import stage_of, to_num

MPOWER_OWNED_DEFAULT = ("name", "partner", "lic", "type", "plat", "fua", "bps", "goLive", "owner")
_RESERVED = ("id", "_version")


class VersionConflictError(Exception):
    def __init__(self, current: int | None):
        self.current = current
        super().__init__(f"Version conflict (current version {current})")


def parse_if_match(value: str | None) -> int | None:
    """'3', '"3"' or 'W/"3"' -> 3; '*' or missing -> None."""
    if not value or value.strip() == "*":
        return None
    m = re.search(r"\d+", value)
    return int(m.group()) if m else -1


def to_api(row: MandateRow) -> dict:
    return {"id": row.id, **copy.deepcopy(row.doc or {}), "_version": row.version}


def clean_doc(doc: dict) -> dict:
    return {k: v for k, v in doc.items() if k not in _RESERVED}


def list_mandates(s: Session) -> list[MandateRow]:
    return list(s.scalars(select(MandateRow).order_by(MandateRow.target_go_live, MandateRow.id)))


def get_mandate(s: Session, mandate_id: str) -> MandateRow | None:
    return s.get(MandateRow, mandate_id)


def get_by_mpower_id(s: Session, mpower_id: str) -> MandateRow | None:
    return s.scalar(select(MandateRow).where(MandateRow.mpower_id == mpower_id))


def _copy_columns(row: MandateRow, doc: dict) -> None:
    row.name = str(doc.get("name") or "")[:300]
    row.partner = str(doc["partner"])[:300] if doc.get("partner") else None
    row.stage = stage_of(doc)
    row.fua_m = to_num(doc.get("fua"))
    row.margin_bps = to_num(doc.get("bps"))
    row.target_go_live = str(doc.get("goLive"))[:10] if doc.get("goLive") else None
    mp = doc.get("mpower") if isinstance(doc.get("mpower"), dict) else None
    row.mpower_id = str(mp["id"]) if mp and mp.get("id") else None


def audit(s: Session, mandate_id: str | None, actor: str, action: str, detail: str = "", source: str = "api") -> None:
    s.add(AuditEventRow(mandate_id=mandate_id, actor=actor[:200], action=action[:60], detail=detail[:4000], source=source))


def save_mandate(
    s: Session,
    mandate_id: str,
    doc: dict,
    *,
    actor: str,
    expected_version: int | None = None,
    action: str = "mandate.saved",
    detail: str = "",
    source: str = "api",
) -> tuple[MandateRow, bool]:
    """Insert or replace a mandate document. Returns (row, created). Caller commits."""
    doc = clean_doc(doc)
    row = s.get(MandateRow, mandate_id)
    created = row is None
    if row is None:
        if expected_version not in (None, 0):
            raise VersionConflictError(None)  # the client thought this record existed
        row = MandateRow(id=mandate_id, doc={})  # version set to 1 by the ORM
        s.add(row)
    elif expected_version is not None and expected_version != row.version:
        raise VersionConflictError(row.version)
    row.doc = doc  # assign a new object so SQLAlchemy sees the JSON change
    _copy_columns(row, doc)
    audit(s, mandate_id, actor, "mandate.created" if created else action, detail, source)
    s.flush()  # the ORM bumps `version` and fails with StaleDataError on a concurrent write
    return row, created


def delete_mandate(s: Session, mandate_id: str, *, actor: str, expected_version: int | None = None) -> bool:
    row = s.get(MandateRow, mandate_id)
    if row is None:
        return False
    if expected_version is not None and expected_version != row.version:
        raise VersionConflictError(row.version)
    s.delete(row)
    audit(s, mandate_id, actor, "mandate.deleted", row.name)
    return True


# ---------------------------------------------------------------- comments
def list_comments(s: Session) -> list[dict]:
    return [{"id": r.id, **(r.doc or {})} for r in s.scalars(select(CommentRow).order_by(CommentRow.id))]


def save_comment(s: Session, comment_id: str, doc: dict) -> dict:
    doc = clean_doc(doc)
    row = s.get(CommentRow, comment_id)
    if row is None:
        row = CommentRow(id=comment_id)
        s.add(row)
    row.doc = doc
    row.mandate_id = str(doc.get("mid"))[:64] if doc.get("mid") else None
    s.flush()
    return {"id": row.id, **doc}


# ---------------------------------------------------------------- sync runs
def sync_run_to_api(r: SyncRunRow | None) -> dict | None:
    if r is None:
        return None

    def iso(d: datetime | None) -> str | None:  # SQLite returns naive datetimes; they are UTC
        if not isinstance(d, datetime):
            return None
        return (d if d.tzinfo else d.replace(tzinfo=UTC)).isoformat()

    return {
        "id": r.id,
        "startedAt": iso(r.started_at),
        "finishedAt": iso(r.finished_at),
        "status": r.status,
        "trigger": r.trigger,
        "dryRun": r.dry_run,
        "pulled": r.pulled,
        "created": r.created,
        "updated": r.updated,
        "unchanged": r.unchanged,
        "writtenBack": r.written_back,
        "errors": r.errors or [],
        "changes": r.changes or [],
    }


def latest_sync_run(s: Session) -> SyncRunRow | None:
    return s.scalar(select(SyncRunRow).order_by(SyncRunRow.id.desc()).limit(1))
