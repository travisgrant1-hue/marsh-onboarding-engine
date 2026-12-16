"""Parity with the beta: run the beta's own JavaScript (extracted from web/index.html by
tests/js/beta_harness.js) and the Python port on the same cases; results must be identical.

Skipped when Node.js is not installed. Runs in Brisbane and Perth (no daylight saving) and
Sydney and Melbourne (daylight saving); the beta uses calendar-day arithmetic, so all must match.
"""

from __future__ import annotations

import copy
import json
import os
import shutil
import subprocess
from datetime import date

import pytest

from app.domain import planning as P
from app.domain.cgt import cgt, cgt_reform
from app.domain.views import partner_status

from .conftest import FIXTURES, ROOT

NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(NODE is None, reason="Node.js not installed")
HARNESS = ROOT / "tests" / "js" / "beta_harness.js"
INDEX = ROOT / "web" / "index.html"
DAYS = ["2026-11-01", "2026-12-16", "2027-01-25", "2027-03-01", "2027-06-15", "2027-12-31"]


def run_js(today: str, mandates: list[dict], cgt_cases: list[dict], tz: str = "Australia/Brisbane") -> dict:
    out = subprocess.run(
        [NODE, str(HARNESS), str(INDEX)],
        input=json.dumps({"today": today, "mandates": mandates, "cgt": cgt_cases}),
        capture_output=True,
        text=True,
        check=True,
        env={**os.environ, "TZ": tz},
        timeout=60,
    )
    return json.loads(out.stdout)


def cases(seed: list[dict]) -> list[dict]:
    out = copy.deepcopy(seed)
    base = seed[0]
    n = 0
    for t in ["Bespoke SMA", "Bespoke SMA via MDA", "Off-the-shelf SMA", "IMA", "Wholesale IMA", "Unknown"]:
        for stage in range(7):
            for go in ["2027-01-31", "2027-03-31", "2027-02-28", "2026-12-20"]:
                n += 1
                checks = {str(stage): [1, 1, 1] if n % 3 == 0 else [1, 0, 1]}
                approvals = {str(stage - 1): {"at": f"2026-{10 + n % 3:02d}-{1 + n % 28:02d}T09:00"}} if n % 2 else {}
                out.append(
                    {
                        **base,
                        "id": f"c{n}",
                        "name": f"Case {n}",
                        "type": t,
                        "stage": stage,
                        "goLive": go,
                        "checks": checks,
                        "approvals": approvals,
                        "fua": [None, 150, 1200.5][n % 3],
                        "bps": [10, None, 12][n % 3],
                        "integ": {"platform": n % 4, "feed": 2},
                    }
                )
    return out


def py_result(m: dict, today: date) -> dict:
    p, s, a = P.plan(m, today), P.status(m, today), P.stage_age(m, today)
    pg = P.projected_go_live(m, today)
    return {
        "id": m["id"],
        "plan": {"s": [[x.isoformat(), y.isoformat()] for x, y in p.s], "crit": p.crit, "cp": p.cp, "floatW": p.float_weeks},
        "status": {"k": s.k, "t": s.t, "late": s.late, "ready": s.ready, "due": s.due},
        "progress": P.progress(m),
        "projGo": pg.isoformat() if pg else None,
        "revK": P.rev_k(m),
        "stageAge": None if not a else {"days": a.days, "sla": a.sla, "over": a.over, "started": a.started},
        "escalation": P.escalation(m, today),
        "partner": partner_status(m, today) if m.get("goLive") else None,
    }


def test_seed_fixture_matches_beta(seed):
    js = run_js("2026-12-16", [], [])
    assert js["seed"] == json.loads((FIXTURES / "beta_seed.json").read_text(encoding="utf-8"))
    assert js["prob0"] == [0.10, 0.25, 0.50, 0.70, 0.85, 0.95, 1]


@pytest.mark.parametrize("today", DAYS)
@pytest.mark.parametrize("tz", ["Australia/Brisbane", "Australia/Perth", "Australia/Sydney", "Australia/Melbourne"])
def test_plan_status_age_escalation_parity(seed, today, tz):
    ms = cases(seed)
    js = run_js(today, ms, [], tz)
    d = date.fromisoformat(today)
    for m, j in zip(ms, js["mandates"], strict=True):
        py = py_result(m, d)
        if j["partner"] is not None:
            py["partner"] = {k: v for k, v in py["partner"].items() if not (v is None and k not in j["partner"])}
        assert py == j, m["id"]


def test_cgt_parity():
    from app.domain.stages import CPI_ASSUMED  # noqa: F401  (same constant as the beta, checked below)

    hold0 = [
        ["Large-cap miner (direct shares)", "Australian equities", 180000, 95000, 1, 1],
        ["Major bank (direct shares)", "Australian equities", 150000, 60000, 1, 1],
        ["Legacy Australian share fund", "Australian equities", 120000, 105000, 1, 0],
        ["Legacy global share fund", "International equities", 210000, 150000, 1, 0],
        ["Global tech ETF (bought 5 months ago)", "International equities", 60000, 52000, 0, 0],
        ["Legacy property trust", "Property & infrastructure", 70000, 82000, 1, 0],
        ["Legacy bond fund", "Fixed income", 120000, 124000, 1, 0],
        ["Cash and term deposits", "Cash", 90000, 90000, 1, 1],
    ]
    losses = [["Loss heavy", "x", 10000, 90000, 1, 0], ["Short gain", "x", 50000, 20000, 0, 0]]
    cs = []
    for rows in (hold0, losses, hold0[:2]):
        for inv in ("individual", "trust", "smsf", "pension", "company"):
            for rate in (0, 16, 30, 37, 45):
                for g, mo in ((2, 3), (0, 0), (10, 18), (-5, 6)):
                    cs.append({"rows": rows, "T": {"inv": inv, "rate": rate, "g": g, "mo": mo}})
    js = run_js("2026-12-16", [], cs)
    for c, j in zip(cs, js["cgt"], strict=True):
        assert cgt(c["rows"], c["T"]) == pytest.approx(j["today"]), c["T"]
        assert cgt_reform(c["rows"], c["T"]) == pytest.approx(j["reform"]), c["T"]



