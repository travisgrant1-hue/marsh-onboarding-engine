"""Request / response models (Pydantic v2).

The mandate document is deliberately permissive about *extra* fields (extra="allow"): the beta
front end owns its document shape (models, trades, ddq, transition, sign, ...) and the API stores
it as-is. The fields the server reasons about are typed and bounded.
"""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from .domain.stages import INTEGRATION_STATUSES, TYPES

ID_PATTERN = r"^[A-Za-z0-9][A-Za-z0-9-]{0,63}$"
DATE_PATTERN = r"^\d{4}-\d{2}-\d{2}"
Num = int | float

MandateType = Literal["Bespoke SMA", "Bespoke SMA via MDA", "Off-the-shelf SMA", "IMA", "Wholesale IMA"]
assert set(MandateType.__args__) == set(TYPES)  # type: ignore[attr-defined]


class MandateDoc(BaseModel):
    """A mandate document exactly as the beta stores it (stage is 0-based, 0..6)."""

    model_config = ConfigDict(
        extra="allow",
        json_schema_extra={
            "example": {
                "name": "Finlinx Wealth",
                "partner": "Finlinx Wealth",
                "loc": "Mackay",
                "lic": "FYG Planners (AR)",
                "type": "Bespoke SMA",
                "plat": "",
                "fua": 600,
                "bps": 10,
                "goLive": "2027-03-31",
                "stage": 2,
                "owner": "Travis Grant",
                "checks": {"0": [1, 1, 1], "1": [1, 1, 1], "2": [1, 0, 0]},
                "approvals": {"0": {}, "1": {}},
                "docs": {"brief": 3, "plan": 3},
                "integ": {},
                "audit": [],
            }
        },
    )

    name: str = Field("", max_length=300)
    partner: str | None = Field(None, max_length=300)
    contact: str | None = Field(None, max_length=300)
    loc: str | None = Field(None, max_length=300)
    lic: str | None = Field(None, max_length=300)
    type: str | None = Field(None, max_length=60)
    plat: str | None = Field(None, max_length=300)
    fua: Num | None = Field(None, ge=0, description="FUA in $ millions")
    bps: Num | None = Field(None, ge=0, le=1000, description="Margin in basis points p.a.")
    goLive: str | None = Field(None, pattern=DATE_PATTERN, description="Target go-live (YYYY-MM-DD)")
    stage: int = Field(0, ge=0, le=6, description="0-based stage index (0 = Intake & qualify, 6 = First 90 days)")
    owner: str | None = Field(None, max_length=300)
    notes: str | None = Field(None, max_length=20000)
    checks: dict[str, list[Any]] | None = None
    approvals: dict[str, Any] | None = None
    docs: dict[str, Any] | None = None
    integ: dict[str, Any] | None = None
    audit: list[dict[str, Any]] | None = Field(None, max_length=500)
    mpower: dict[str, Any] | None = None


class MandateCreate(BaseModel):
    """POST /v1/mandates (published v1 draft shape)."""

    model_config = ConfigDict(extra="forbid")
    name: str = Field(..., min_length=1, max_length=300)
    partner: str | None = Field(None, max_length=300)
    location: str | None = Field(None, max_length=300)
    licensee: str | None = Field(None, max_length=300)
    type: MandateType
    platform: str | None = Field(None, max_length=300)
    fuaMillions: Num | None = Field(None, ge=0)
    marginBps: Num | None = Field(None, ge=0, le=1000)
    targetGoLive: str = Field(..., pattern=DATE_PATTERN + "$")
    sourceText: str | None = Field(None, max_length=50000, description="Original email or note, kept for audit")


class CommentDoc(BaseModel):
    model_config = ConfigDict(extra="allow")
    mid: str | None = Field(None, max_length=64, description="Mandate id")
    text: str | None = Field(None, max_length=20000)


class GateApproval(BaseModel):
    model_config = ConfigDict(extra="forbid")
    note: str | None = Field(None, max_length=2000)
    evidenceDocumentIds: list[str] = Field(default_factory=list, max_length=50)


class GateApproved(BaseModel):
    approved: str
    newStage: int = Field(..., description="New current stage, 1-based (1..7)")
    mandate: dict[str, Any]


class IntegrationUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    status: Literal[INTEGRATION_STATUSES]  # type: ignore[valid-type]
    detail: str | None = Field(None, max_length=2000)
    externalRef: str | None = Field(None, max_length=200)


DOC_STATUSES = ("not_started", "drafting", "with_legal", "complete", "executed")


class DocumentUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    status: Literal[DOC_STATUSES]  # type: ignore[valid-type]


class PartnerStage(BaseModel):
    number: int
    name: str


class WaitingOn(BaseModel):
    party: str
    action: str


class PartnerStatus(BaseModel):
    """Partner-safe: no margin, revenue, internal notes or other partners."""

    id: str
    name: str | None
    partner: str | None
    stage: PartnerStage
    status: Literal["on_track", "behind_plan", "live"]
    expectedGoLive: str | None
    waitingOn: WaitingOn | None
    integrations: dict[str, str]
    contact: str | None


class ApiConfig(BaseModel):
    mode: Literal["api"] = "api"
    base: str = "/v1"
    source: str = "MPOWER"
    pollSeconds: int = 15


class Meta(BaseModel):
    mode: Literal["api"] = "api"
    source: str = "MPOWER"
    lastSync: dict[str, Any] | None
    mpowerConfigured: bool
    mock: bool
    authMode: str
    warnings: list[str]
    writeback: bool
    dryRun: bool
    syncIntervalMinutes: int
    ownedByMpower: list[str]
    version: str
