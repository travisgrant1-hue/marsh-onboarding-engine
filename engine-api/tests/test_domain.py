"""Domain logic with expected values derived by hand (see comments) from the beta's rules."""

from __future__ import annotations

from datetime import date

import pytest

from app.domain import planning as P
from app.domain.cgt import cgt, cgt_reform
from app.domain.stages import TYPES
from app.domain.views import partner_status, pipeline_summary, plan_view

TODAY = date(2026, 12, 16)


def by_id(seed, i):
    return next(m for m in seed if m["id"] == i)


# ---------------------------------------------------------------- plan (backward scheduling)
def test_plan_bespoke_sma_chesterfields(seed):
    # Bespoke SMA weeks [1,2,4,3,4,3,13]; go-live 2027-02-26 (a Friday)
    p = P.plan(by_id(seed, "chesterfields"), TODAY)
    iso = [(a.isoformat(), b.isoformat()) for a, b in p.s]
    assert iso[5] == ("2027-02-05", "2027-02-26")  # go-live: 3 weeks ending at target
    assert iso[4] == ("2027-01-08", "2027-02-05")  # platform: 4 weeks before
    assert iso[2] == ("2026-12-11", "2027-01-08")  # contracts: 4 weeks, ends where platform starts
    assert iso[3] == ("2026-12-18", "2027-01-08")  # investment: 3 weeks, in parallel
    assert iso[1] == ("2026-11-27", "2026-12-11")  # DD ends at the earlier parallel start
    assert iso[0] == ("2026-11-20", "2026-11-27")
    assert iso[6] == ("2027-02-26", "2027-05-28")  # 13 weeks after go-live
    assert p.cp == 2 and p.crit == [0, 1, 2, 4, 5] and p.float_weeks == 1


@pytest.mark.parametrize(
    "mtype,cp,float_w",
    [
        ("Bespoke SMA via MDA", 2, 3),
        ("Wholesale IMA", 2, 5),
        ("Off-the-shelf SMA", 2, 1),
        ("IMA", 2, 2),
    ],
)
def test_plan_critical_stream_and_float(mtype, cp, float_w):
    p = P.plan({"type": mtype, "goLive": "2027-06-30"}, TODAY)
    assert (p.cp, p.float_weeks) == (cp, float_w)


def test_plan_investment_on_critical_path_when_longer(monkeypatch):
    monkeypatch.setitem(TYPES, "Test type", (1, 1, 2, 5, 1, 1, 1))
    p = P.plan({"type": "Test type", "goLive": "2027-06-30"}, TODAY)
    assert p.cp == 3 and p.crit == [0, 1, 3, 4, 5] and p.float_weeks == 3


def test_plan_unknown_type_and_missing_date_fall_back():
    p = P.plan({"type": "Something else"}, TODAY)  # Bespoke SMA durations, go-live = today
    assert p.s[5] == (date(2026, 11, 25), TODAY)


def test_parse_d_rolls_over_like_javascript():
    assert P.parse_d("2027-02-30") == date(2027, 3, 2)
    assert P.parse_d("2027-13-01") == date(2028, 1, 1)
    assert P.parse_d("2027-03-31T10:00") == date(2027, 3, 31)
    assert P.parse_d("") is None and P.parse_d(None) is None


# ---------------------------------------------------------------- status
def test_status_on_plan_for_seed(seed):
    # Chesterfields stage 4 ends 2027-02-05 -> 51 days away; Futuro (Wholesale IMA) stage 2 ends 2027-04-02 -> 107
    s = P.status(by_id(seed, "chesterfields"), TODAY)
    assert (s.k, s.t, s.late, s.ready, s.due) == ("ok", "On plan", 0, False, 51)
    assert P.status(by_id(seed, "futuro"), TODAY).due == 107
    assert P.status(by_id(seed, "finlinx"), TODAY).due == 56  # stage 2 ends 2027-02-10
    assert P.status(by_id(seed, "oxlade"), TODAY).due == 244  # stage 0 ends 2027-08-17


def test_status_late_and_very_late(seed):
    m = {**by_id(seed, "chesterfields"), "stage": 0}  # stage 0 ended 2026-11-27
    assert P.status(m, TODAY).t == "19d behind plan" and P.status(m, TODAY).k == "late"
    s = P.status(m, date(2027, 1, 10))
    assert (s.k, s.late) == ("vlate", 44)
    assert P.projected_go_live(m, TODAY) == date(2027, 3, 17)  # 2027-02-26 + 19 days


def test_status_due_soon_ready_and_live(seed):
    m = by_id(seed, "chesterfields")
    assert P.status(m, date(2027, 1, 25)).t == "Due in 11d"
    ready = {**m, "checks": {**m["checks"], "4": [1, 1, 1]}}
    assert P.status(ready, TODAY).t == "Ready for gate" and P.status(ready, TODAY).outstanding == []
    assert P.status(m, TODAY).outstanding == ["RE / PDS and menu updated", "Data feeds tested"]
    assert P.status({**m, "stage": 6}, TODAY).t == "Live"


# ---------------------------------------------------------------- revenue, progress
def test_revenue_k(seed):
    assert P.rev_k(by_id(seed, "finlinx")) == 600  # $600m x 10bps = $600k p.a.
    assert P.rev_k(by_id(seed, "oxlade")) == 500
    assert P.rev_k(by_id(seed, "chesterfields")) is None  # FUA not recorded
    assert P.rev_k({"fua": 150, "bps": 0}) is None
    assert P.rev_k({"fua": "250", "bps": "12"}) == 300


def test_progress(seed):
    assert P.progress(by_id(seed, "finlinx")) == 39  # 6 + 1 of 18
    assert P.progress(by_id(seed, "chesterfields")) == 72  # 12 + 1 of 18
    assert P.progress(by_id(seed, "oxlade")) == 6  # 1 of 18 = 5.56


def test_js_round_half_up():
    assert P.js_round(2.5) == 3 and P.js_round(-0.5) == 0 and round(2.5) == 2


# ---------------------------------------------------------------- time in stage, escalation
def test_stage_age_without_approval_date(seed):
    a = P.stage_age(by_id(seed, "finlinx"), TODAY)  # stage 2 planned from 2027-01-13: not entered yet
    assert (a.days, a.sla, a.over, a.started) == (0, 28, False, True)
    assert P.escalation(by_id(seed, "finlinx"), TODAY) == 0


@pytest.mark.parametrize(
    "approved_at,days,level", [("2026-11-30T09:00", 16, 0), ("2026-11-10T09:00", 36, 1), ("2026-11-01T09:00", 45, 2)]
)
def test_escalation_levels(seed, approved_at, days, level):
    m = by_id(seed, "finlinx")
    m["approvals"]["1"] = {"at": approved_at}  # DD gate approved -> entered contracts that day
    a = P.stage_age(m, TODAY)
    assert a.days == days and a.sla == 28
    assert P.escalation(m, TODAY) == level  # >28 days: manager; >42 days: Head of Wealth Management


def test_stage_age_none_when_live():
    assert P.stage_age({"stage": 6, "goLive": "2026-01-01"}, TODAY) is None


# ---------------------------------------------------------------- views
def test_partner_status_has_no_commercials(seed):
    ps = partner_status(by_id(seed, "chesterfields"), TODAY)
    assert ps["stage"] == {"number": 5, "name": "Platform set-up"}
    assert ps["integrations"] == {"platform": "in_progress", "re": "in_progress", "feed": "not_started", "trade": "not_started"}
    assert ps["status"] == "on_track" and ps["expectedGoLive"] == "2027-02-26"
    flat = str(ps)
    for secret in ("bps", "fua", "notes", "revenue", "margin"):
        assert secret not in flat


def test_plan_view(seed):
    v = plan_view(by_id(seed, "futuro"), TODAY)
    assert v["criticalStream"] == "Commercials & contracts" and v["floatWeeks"] == 5
    assert v["stages"][2]["plannedFinish"] == "2027-04-02" and v["stages"][2]["onCriticalPath"]
    assert not v["stages"][3]["onCriticalPath"]


def test_pipeline_summary(seed):
    s = pipeline_summary(seed, TODAY)
    assert s["count"] == 4 and s["inFlight"] == 4 and s["notYetSized"] == 2
    assert s["fuaInFlightM"] == 1100 and s["revenueOnceLiveKPa"] == 1100  # $1.1b FUA, $1.1m p.a.
    assert s["weightedPipelineKPa"] == pytest.approx(600 * 0.5 + 500 * 0.10)  # Finlinx stage 3, Oxlade stage 1
    assert s["revenueAtRisk"]["perMonthOfDelayK"] == pytest.approx(1100 / 12)
    assert s["assumptions"]["stageProbabilities"] == [0.10, 0.25, 0.50, 0.70, 0.85, 0.95, 1.0]
    late = [{**seed[0], "stage": 0, "goLive": "2027-02-26"}]  # Finlinx economics, 19 days behind
    assert pipeline_summary(late, TODAY)["revenueAtRisk"]["lostToSlippageSoFarK"] == pytest.approx(600 / 12 * 19 / 30.4)


# ---------------------------------------------------------------- CGT (hand-calculated)
ROWS = [
    ["A", "Australian equities", 100000, 60000, 1, 0],  # discount gain 40,000
    ["B", "International equities", 50000, 40000, 0, 0],  # non-discount gain 10,000
    ["C", "Fixed income", 30000, 45000, 1, 0],
]  # loss 15,000


def test_cgt_today_individual():
    # loss 15,000 offsets non-discount 10,000 first, then 5,000 of the discount gain -> 35,000 x 50% = 17,500
    r = cgt(ROWS, {"inv": "individual", "rate": 37})
    assert r["gross"] == 50000 and r["loss"] == 15000 and r["net"] == 17500 and r["carry"] == 0
    assert r["rate"] == 39 and r["tax"] == pytest.approx(6825)  # 37% + 2% Medicare levy


@pytest.mark.parametrize("inv,tax", [("smsf", 35000 * 2 / 3 * 0.15), ("company", 35000 * 0.30), ("pension", 0)])
def test_cgt_today_other_investors(inv, tax):
    assert cgt(ROWS, {"inv": inv, "rate": 37})["tax"] == pytest.approx(tax)


def test_cgt_carry_forward_loss():
    r = cgt([["X", "", 10000, 30000, 1, 0]], {"inv": "individual", "rate": 37})
    assert r["tax"] == 0 and r["carry"] == 20000


def test_cgt_reform_individual():
    # g = 2% growth since 1 July 2027, 3 months indexation at 2.5% CPI -> index 1.00625
    r = cgt_reform(ROWS, {"inv": "individual", "rate": 37, "g": 2, "mo": 3})
    pre_mv = [100000 / 1.02, 50000 / 1.02, 30000 / 1.02]
    d, nd, loss = pre_mv[0] - 60000, pre_mv[1] - 40000, 45000 - pre_mv[2]
    pre_tax = (d - (loss - nd)) * 0.5 * 0.39
    post = 180000 - 180000 / 1.02 * 1.00625
    assert r["pre"] == pytest.approx(pre_tax) and r["pre"] == pytest.approx(6136.7647, abs=1e-3)
    assert r["post"] == pytest.approx(post) and r["post"] == pytest.approx(2426.4706, abs=1e-3)
    assert r["postTax"] == pytest.approx(post * 0.39) and r["tax"] == pytest.approx(pre_tax + post * 0.39)


def test_cgt_reform_30_percent_floor_and_unchanged_investors():
    r = cgt_reform(ROWS, {"inv": "individual", "rate": 0, "g": 2, "mo": 3})
    assert r["rate"] == 30 and r["pre"] == 0  # nil marginal rate today, 30% minimum on post-reform growth
    c = cgt_reform(ROWS, {"inv": "company", "rate": 37, "g": 2, "mo": 3})
    assert c["tax"] == pytest.approx(10500) and c["post"] == 0 and c["postTax"] == 0
