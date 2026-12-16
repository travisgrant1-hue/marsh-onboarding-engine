"""Plan engine: backward scheduling, critical path, status, time in stage, escalation, revenue.

Python port of plan(), status(), progress(), projGo(), revK(), stageAge() and
escalation() from the beta front end. Results are intended to be identical.

Conventions (same as the beta):
- `m` is a mandate document (dict) as stored by the beta: stage is 0-based (0..6),
  checks / approvals are keyed by stage index (JSON turns those keys into strings).
- Dates are calendar dates. The beta works in browser-local midnight timestamps;
  here we use whole days, which matches the beta in any time zone without daylight
  saving (e.g. Australia/Brisbane, Australia/Perth). See docs/VETTING.md.
- Money: revK() is annual revenue in $k = FUA ($m) × margin (bps) / 10.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from .stages import DEFAULT_TYPE, LIVE_STAGE, STAGES, TYPES

_DATE_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})")


# ---------------------------------------------------------------- helpers
def js_round(x: float) -> int:
    """JavaScript Math.round (half rounds up), unlike Python's banker's rounding."""
    return math.floor(x + 0.5)


def to_num(v: Any) -> float | None:
    """Coerce a JSON value to a number the way the beta's arithmetic would; None if not numeric."""
    if v is None or isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v) if math.isfinite(v) else None
    try:
        f = float(str(v).strip())
        return f if math.isfinite(f) else None
    except ValueError:
        return None


def parse_d(s: Any) -> date | None:
    """parseD(): 'YYYY-MM-DD...' -> date. Out-of-range parts roll over like JS `new Date(y, m-1, d)`."""
    m = _DATE_RE.match(str(s or ""))
    if not m:
        return None
    y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
    y += (mo - 1) // 12
    mo = (mo - 1) % 12 + 1
    return date(y, mo, 1) + timedelta(days=d - 1)


def iso_d(d: date | None) -> str | None:
    return d.isoformat() if d else None


def today_in(tz: str = "Australia/Brisbane") -> date:
    return datetime.now(ZoneInfo(tz)).date()


def stamp(tz: str = "Australia/Brisbane") -> str:
    """stamp(): local 'YYYY-MM-DDTHH:MM', the format the beta uses in audit entries and approvals."""
    return datetime.now(ZoneInfo(tz)).strftime("%Y-%m-%dT%H:%M")


def stage_of(m: dict) -> int:
    s = to_num(m.get("stage"))
    return max(0, min(LIVE_STAGE, int(s))) if s is not None else 0


def _keyed(obj: Any, i: int) -> Any:
    """Read checks[i] / approvals[i] whether keys are ints (Python) or strings (JSON)."""
    if isinstance(obj, dict):
        return obj.get(str(i), obj.get(i))
    if isinstance(obj, list) and 0 <= i < len(obj):
        return obj[i]
    return None


def durations_weeks(m: dict) -> tuple[int, ...]:
    return TYPES.get(m.get("type") or "", TYPES[DEFAULT_TYPE])


# ---------------------------------------------------------------- plan
@dataclass
class Plan:
    s: list[tuple[date, date]]  # planned (start, finish) for stages 0..6
    crit: list[int]  # stages on the critical path
    cp: int  # 2 (contracts) or 3 (investment design): the longer of the two parallel streams
    float_weeks: float  # float on the shorter parallel stream
    target: date


def plan(m: dict, today: date) -> Plan:
    """Back-schedule every stage from target go-live.

    Go-live (5) ends at target; platform (4) ends where go-live starts; contracts (2) and
    investment design (3) run in parallel and both end where platform starts; DD (1) ends
    where the earlier of those two starts; intake (0) precedes DD; first 90 days (6) follows go-live.
    """
    d = [w * 7 for w in durations_weeks(m)]
    g = parse_d(m.get("goLive")) or today
    s: list[tuple[date, date] | None] = [None] * 7
    s[5] = (g - timedelta(d[5]), g)
    s[4] = (s[5][0] - timedelta(d[4]), s[5][0])
    p = s[4][0]
    s[2] = (p - timedelta(d[2]), p)
    s[3] = (p - timedelta(d[3]), p)
    dd = min(s[2][0], s[3][0])
    s[1] = (dd - timedelta(d[1]), dd)
    s[0] = (s[1][0] - timedelta(d[0]), s[1][0])
    s[6] = (g, g + timedelta(d[6]))
    cp = 2 if d[2] >= d[3] else 3
    return Plan(s=s, crit=[0, 1, cp, 4, 5], cp=cp, float_weeks=abs(d[2] - d[3]) / 7, target=g)  # type: ignore[arg-type]


# ---------------------------------------------------------------- status
@dataclass
class Status:
    k: str  # ok | late | vlate | ready (CSS class in the beta)
    t: str  # label
    late: int  # days behind plan for the current stage
    ready: bool  # current stage's checklist complete
    due: int | None = None
    outstanding: list[str] = field(default_factory=list)


def outstanding_checks(m: dict) -> list[str]:
    st = stage_of(m)
    ck = _keyed(m.get("checks") or {}, st) or []
    return [name for i, name in enumerate(STAGES[st].checks) if not (i < len(ck) and ck[i])]


def status(m: dict, today: date) -> Status:
    st = stage_of(m)
    missing = outstanding_checks(m)
    ready = not missing
    if st >= LIVE_STAGE:
        return Status("ok", "Live", 0, ready, outstanding=missing)
    end = plan(m, today).s[st][1]
    late = max(0, (today - end).days)
    if late:
        return Status("vlate" if late > 30 else "late", f"{late}d behind plan", late, ready, outstanding=missing)
    if ready:
        return Status("ready", "Ready for gate", late, ready, outstanding=missing)
    due = (end - today).days
    return Status("ok", f"Due in {due}d" if due <= 14 else "On plan", late, ready, due, outstanding=missing)


def progress(m: dict) -> int:
    """Percentage of the 18 checklist items in stages 1–6 that are done."""
    st = stage_of(m)
    done = 0
    for i, s in enumerate(STAGES[:6]):
        if i < st:
            done += len(s.checks)
        elif i == st:
            done += sum(1 for x in (_keyed(m.get("checks") or {}, i) or []) if x)
    return js_round(done / 18 * 100)


def projected_go_live(m: dict, today: date) -> date | None:
    """projGo(): target go-live pushed out by the current stage's slippage."""
    g = parse_d(m.get("goLive"))
    return g + timedelta(days=status(m, today).late) if g else None


def rev_k(m: dict) -> float | None:
    """revK(): annual revenue in $k = FUA ($m) × margin (bps) / 10; None when not sized."""
    fua, bps = to_num(m.get("fua")), to_num(m.get("bps"))
    return fua * bps / 10 if (fua and fua > 0 and bps and bps > 0) else None


# ---------------------------------------------------------------- time in stage
@dataclass
class StageAge:
    days: int
    sla: int
    over: bool
    started: bool


def stage_age(m: dict, today: date) -> StageAge | None:
    st = stage_of(m)
    if st >= LIVE_STAGE:
        return None
    prev = _keyed(m.get("approvals") or {}, st - 1)  # like the beta, also reads key "-1" at stage 0
    at = parse_d(prev.get("at")) if isinstance(prev, dict) and prev.get("at") else None
    p = plan(m, today)
    entered = at if at else min(p.s[st][0], today)
    days = max(0, (today - entered).days)
    sla = (p.s[st][1] - p.s[st][0]).days
    return StageAge(days=days, sla=sla, over=days > sla, started=not entered > today)


def escalation(m: dict, today: date) -> int:
    """0 = none; 1 = past plan (to the gate owner's manager); 2 = past 150% (to the Head of Wealth Management)."""
    a = stage_age(m, today)
    if not a or not a.started:
        return 0
    return 2 if a.days > a.sla * 1.5 else 1 if a.days > a.sla else 0
