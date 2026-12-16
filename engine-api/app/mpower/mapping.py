"""Load and apply the MPOWER field map (mapping.yaml).

Run `python -m app.mpower.mapping --check [path]` to validate a mapping file and print the
OData query it produces.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from ..domain.planning import parse_d, to_num

FORMATTED = "@OData.Community.Display.V1.FormattedValue"
FIELD_TYPES = {"string", "number", "date", "choice"}
OUTBOUND_VALUES = {
    "stage_number",
    "stage_name",
    "gate_status",
    "last_gate_approved",
    "projected_go_live",
    "onboarding_url",
}
DEFAULT_PATH = Path(__file__).with_name("mapping.yaml")


class MappingError(ValueError):
    """A record could not be mapped (bad or missing value)."""


@dataclass(frozen=True)
class FieldSpec:
    name: str
    columns: tuple[str, ...]
    type: str = "string"
    formatted: bool = False
    allowed: tuple[str, ...] | None = None
    keep_if_blank: bool = False

    @classmethod
    def parse(cls, name: str, raw: dict) -> FieldSpec:
        if not isinstance(raw, dict):
            raise ValueError(f"{name}: expected a mapping")
        cols = raw.get("columns") or ([raw["column"]] if raw.get("column") else [])
        if not cols or not all(isinstance(c, str) and c for c in cols):
            raise ValueError(f"{name}: needs `column` or `columns`")
        t = raw.get("type", "string")
        if t not in FIELD_TYPES:
            raise ValueError(f"{name}: unknown type {t!r}")
        allowed = raw.get("allowed")
        return cls(
            name, tuple(cols), t, bool(raw.get("formatted")), tuple(allowed) if allowed else None, bool(raw.get("keep_if_blank"))
        )

    def read(self, rec: dict) -> Any:
        """First non-blank value across the candidate columns, converted to the engine's type."""
        for col in self.columns:
            raw = _get(rec, col, self.formatted)
            if raw is None or (isinstance(raw, str) and not raw.strip()):
                continue
            return self._convert(raw, col)
        return None

    def _convert(self, raw: Any, col: str) -> Any:
        if self.type == "number":
            n = to_num(raw)
            if n is None:
                raise MappingError(f"{self.name}: {col} is not a number ({raw!r})")
            if n < 0:
                raise MappingError(f"{self.name}: {col} is negative ({raw!r})")
            return int(n) if n.is_integer() else n
        if self.type == "date":
            d = parse_d(str(raw)[:10])
            if not d:
                raise MappingError(f"{self.name}: {col} is not a date ({raw!r})")
            return d.isoformat()
        val = str(raw).strip()
        if self.allowed and val not in self.allowed:
            raise MappingError(f"{self.name}: {col} value {val!r} is not one of {list(self.allowed)}")
        return val


def _get(rec: dict, col: str, formatted: bool) -> Any:
    if "/" in col:  # expanded lookup, e.g. parentaccountid/name
        cur: Any = rec
        for part in col.split("/"):
            if not isinstance(cur, dict):
                return None
            cur = cur.get(part)
        return cur
    if formatted and (col + FORMATTED) in rec:
        return rec[col + FORMATTED]
    return rec.get(col)


@dataclass
class MappedRecord:
    mpower_id: str
    owned: dict[str, Any]
    create_only: dict[str, Any]
    metadata: dict[str, Any]


@dataclass
class Mapping:
    entity_set: str
    primary_key: str
    api_version: str
    page_size: int
    filters: list[str]
    expand: str | None
    match_unlinked_by_name: bool
    owned: list[FieldSpec]
    create_only: list[FieldSpec]
    metadata: list[FieldSpec]
    outbound: dict[str, str] = field(default_factory=dict)

    # ------------------------------------------------------------ loading
    @classmethod
    def load(cls, path: Path | str = DEFAULT_PATH) -> Mapping:
        with open(path, encoding="utf-8") as f:
            raw = yaml.safe_load(f) or {}
        return cls.from_dict(raw)

    @classmethod
    def from_dict(cls, raw: dict) -> Mapping:
        def specs(section: str) -> list[FieldSpec]:
            return [FieldSpec.parse(k, v) for k, v in (raw.get(section) or {}).items()]

        outbound = {str(k): str(v) for k, v in (raw.get("outbound") or {}).items()}
        bad = [v for v in outbound.values() if v not in OUTBOUND_VALUES]
        if bad:
            raise ValueError(f"outbound: unknown engine values {bad}; allowed {sorted(OUTBOUND_VALUES)}")
        filters = raw.get("filter") or []
        if isinstance(filters, str):
            filters = [filters]
        m = cls(
            entity_set=raw.get("entity_set", "opportunities"),
            primary_key=raw.get("primary_key", "opportunityid"),
            api_version=str(raw.get("api_version", "v9.2")),
            page_size=int(raw.get("page_size", 500)),
            filters=[str(x) for x in filters],
            expand=raw.get("expand"),
            match_unlinked_by_name=bool(raw.get("match_unlinked_by_name", True)),
            owned=specs("owned"),
            create_only=specs("create_only"),
            metadata=specs("metadata"),
            outbound=outbound,
        )
        if not any(s.name == "name" for s in m.owned):
            raise ValueError("owned: a `name` field is required")
        return m

    # ------------------------------------------------------------ queries
    @property
    def owned_fields(self) -> list[str]:
        return [s.name for s in self.owned]

    def select_columns(self) -> list[str]:
        cols = {self.primary_key}
        for s in self.owned + self.create_only + self.metadata:
            cols.update(c for c in s.columns if "/" not in c)
        return sorted(cols)

    def query_params(self) -> dict[str, str]:
        p = {"$select": ",".join(self.select_columns())}
        if self.filters:
            p["$filter"] = " and ".join(f"({f})" for f in self.filters)
        if self.expand:
            p["$expand"] = self.expand
        return p

    # ------------------------------------------------------------ records
    def to_engine(self, rec: dict) -> MappedRecord:
        mpower_id = rec.get(self.primary_key)
        if not mpower_id:
            raise MappingError(f"record has no {self.primary_key}")
        owned = {s.name: s.read(rec) for s in self.owned}
        if not owned.get("name"):
            raise MappingError("name is blank")
        return MappedRecord(
            mpower_id=str(mpower_id),
            owned=owned,
            create_only={s.name: s.read(rec) for s in self.create_only},
            metadata={s.name: _safe_read(s, rec) for s in self.metadata},
        )

    def to_mpower(self, values: dict[str, Any]) -> dict[str, Any]:
        """Build the PATCH body from engine values keyed by OUTBOUND_VALUES."""
        return {col: values.get(src) for col, src in self.outbound.items()}


def _safe_read(spec: FieldSpec, rec: dict) -> Any:
    try:
        return spec.read(rec)
    except MappingError:
        return None  # metadata is informational; never fail a record over it


def _main(argv: list[str]) -> int:
    path = Path(argv[1]) if len(argv) > 1 and not argv[1].startswith("-") else DEFAULT_PATH
    if len(argv) > 2:
        path = Path(argv[2])
    m = Mapping.load(path)
    print(f"OK: {path}")
    print("MPOWER-owned fields:", ", ".join(m.owned_fields))
    print("Query:", m.query_params())
    print("Write-back columns:", ", ".join(m.outbound) or "(none)")
    placeholders = sorted(
        {c.split("/")[0] for s in m.owned + m.create_only + m.metadata for c in s.columns if c.startswith("mi_")}
        | {c for c in m.outbound if c.startswith("mi_")}
    )
    print("PLACEHOLDER columns to confirm with the MPOWER team:", ", ".join(placeholders))
    return 0


if __name__ == "__main__":
    raise SystemExit(_main(sys.argv))
