"""Database: SQLAlchemy 2.x models and session handling.

Works with SQLite (default, a single file) and PostgreSQL / Azure Database for PostgreSQL
(set DATABASE_URL). The full mandate document is stored as JSON in `mandates.doc`, exactly
as the beta front end shapes it; a few columns are copied out of the document so they can be
indexed and queried (stage, partner, FUA, margin, target go-live, MPOWER id).

Tables are created on start-up (`Base.metadata.create_all`). For production schema changes,
introduce Alembic migrations (see docs/VETTING.md, known limitations).
"""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, datetime

from sqlalchemy import (
    JSON,
    DateTime,
    Float,
    Integer,
    String,
    Text,
    create_engine,
    event,
)
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker


def utcnow() -> datetime:
    return datetime.now(UTC)


class Base(DeclarativeBase):
    pass


class MandateRow(Base):
    __tablename__ = "mandates"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    mpower_id: Mapped[str | None] = mapped_column(String(64), unique=True, nullable=True, index=True)
    name: Mapped[str] = mapped_column(String(300), default="")
    partner: Mapped[str | None] = mapped_column(String(300), nullable=True, index=True)
    stage: Mapped[int] = mapped_column(Integer, default=0, index=True)
    fua_m: Mapped[float | None] = mapped_column(Float, nullable=True)
    margin_bps: Mapped[float | None] = mapped_column(Float, nullable=True)
    target_go_live: Mapped[str | None] = mapped_column(String(10), nullable=True)  # ISO date
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    doc: Mapped[dict] = mapped_column(JSON, default=dict)

    __mapper_args__ = {"version_id_col": version}  # optimistic concurrency at the ORM level too


class CommentRow(Base):
    __tablename__ = "comments"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    mandate_id: Mapped[str | None] = mapped_column(String(64), index=True, nullable=True)
    doc: Mapped[dict] = mapped_column(JSON, default=dict)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class SyncRunRow(Base):
    __tablename__ = "sync_runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="running")  # running | ok | partial | failed
    trigger: Mapped[str] = mapped_column(String(20), default="manual")  # manual | scheduled | startup
    dry_run: Mapped[bool] = mapped_column(default=False)
    pulled: Mapped[int] = mapped_column(Integer, default=0)
    created: Mapped[int] = mapped_column(Integer, default=0)
    updated: Mapped[int] = mapped_column(Integer, default=0)
    unchanged: Mapped[int] = mapped_column(Integer, default=0)
    written_back: Mapped[int] = mapped_column(Integer, default=0)
    errors: Mapped[list] = mapped_column(JSON, default=list)  # per-record errors; a run never aborts on one
    changes: Mapped[list] = mapped_column(JSON, default=list)  # what changed (or would change, in a dry run)


class MpowerWritebackRow(Base):
    """Last onboarding values written back to each MPOWER opportunity, so a sync only PATCHes
    when something changed. Kept outside the mandate document so write-back never bumps the
    mandate's version (which would cause needless If-Match conflicts for users)."""

    __tablename__ = "mpower_writebacks"

    mandate_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    mpower_id: Mapped[str] = mapped_column(String(64))
    body: Mapped[dict] = mapped_column(JSON, default=dict)
    pushed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class AuditEventRow(Base):
    """Append-only, server-side audit log. The mandate document also carries the beta's
    own `audit` list (last 80 entries, shown in the UI); this table is the durable record
    that clients cannot rewrite."""

    __tablename__ = "audit_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    mandate_id: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)  # kept after delete
    actor: Mapped[str] = mapped_column(String(200))
    action: Mapped[str] = mapped_column(String(60))
    detail: Mapped[str] = mapped_column(Text, default="")
    source: Mapped[str] = mapped_column(String(20), default="api")  # api | mpower-sync


# ---------------------------------------------------------------- engine / sessions
_engine: Engine | None = None
_Session: sessionmaker[Session] | None = None


def init_db(url: str) -> Engine:
    global _engine, _Session
    kwargs: dict = {"pool_pre_ping": True}
    if url.startswith("sqlite"):
        kwargs["connect_args"] = {"check_same_thread": False}
    _engine = create_engine(url, **kwargs)
    if url.startswith("sqlite"):

        @event.listens_for(_engine, "connect")
        def _sqlite_pragmas(dbapi_conn, _):  # noqa: ANN001
            cur = dbapi_conn.cursor()
            cur.execute("PRAGMA foreign_keys=ON")
            cur.execute("PRAGMA journal_mode=WAL")
            cur.close()

    Base.metadata.create_all(_engine)
    _Session = sessionmaker(_engine, expire_on_commit=False)
    return _engine


def get_engine() -> Engine:
    assert _engine is not None, "init_db() not called"
    return _engine


def session_scope() -> Session:
    assert _Session is not None, "init_db() not called"
    return _Session()


def get_session() -> Iterator[Session]:
    """FastAPI dependency."""
    s = session_scope()
    try:
        yield s
    finally:
        s.close()
