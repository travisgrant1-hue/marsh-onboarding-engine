"""Read models built from mandate documents: partner-safe status, plan view, pipeline summary."""

from __future__ import annotations

from datetime import date

from .planning import (
    escalation,
    iso_d,
    plan,
    progress,
    projected_go_live,
    rev_k,
    stage_age,
    stage_of,
    status,
    to_num,
)
from .stages import (
    CONNECTORS,
    DEFAULT_STAGE_PROBABILITIES,
    ESCALATE_TO,
    INTEGRATION_STATUSES,
    LIVE_STAGE,
    PASK,
    PSTAGE,
    STAGES,
)


def integration_code(v) -> str:
    n = to_num(v)
    i = int(n) if n is not None and 0 <= n < len(INTEGRATION_STATUSES) else 0
    return INTEGRATION_STATUSES[i]


def partner_status(m: dict, today: date) -> dict:
    """partnerStatus() from the beta: no margin, revenue, notes, checklists or other partners."""
    st = stage_of(m)
    s = status(m, today)
    integ = m.get("integ") or {}
    return {
        "id": m.get("id"),
        "name": m.get("name"),
        "partner": m.get("partner") or None,
        "stage": {"number": st + 1, "name": PSTAGE[st]},
        "status": "live" if st >= LIVE_STAGE else "behind_plan" if s.late else "on_track",
        "expectedGoLive": iso_d(projected_go_live(m, today)),
        "waitingOn": {"party": "partner", "action": PASK[st]} if st < LIVE_STAGE else None,
        "integrations": {k: integration_code(integ.get(k)) for k, ext in CONNECTORS.items() if ext},
        "contact": m.get("owner") or None,
    }


def plan_view(m: dict, today: date) -> dict:
    p = plan(m, today)
    st = stage_of(m)
    s = status(m, today)
    age = stage_age(m, today)
    esc = escalation(m, today)
    return {
        "id": m.get("id"),
        "type": m.get("type"),
        "targetGoLive": iso_d(p.target),
        "projectedGoLive": iso_d(projected_go_live(m, today)),
        "criticalPath": [STAGES[i].name for i in p.crit],
        "criticalStream": "Commercials & contracts" if p.cp == 2 else "Investment design",
        "floatWeeks": p.float_weeks,
        "currentStage": st + 1,
        "status": {"label": s.t, "daysBehind": s.late, "readyForGate": s.ready, "outstanding": s.outstanding},
        "progressPct": progress(m),
        "timeInStage": None if not age else {"days": age.days, "planDays": age.sla, "over": age.over, "started": age.started},
        "escalation": {"level": esc, "to": ESCALATE_TO[esc] or None},
        "stages": [
            {
                "stage": i + 1,
                "name": STAGES[i].name,
                "plannedStart": iso_d(p.s[i][0]),
                "plannedFinish": iso_d(p.s[i][1]),
                "gate": STAGES[i].gate,
                "gateOwner": STAGES[i].owner,
                "onCriticalPath": i in p.crit,
            }
            for i in range(7)
        ],
        "asOf": iso_d(today),
    }


def summary_row(m: dict, today: date) -> dict:
    s = status(m, today)
    return {
        "id": m.get("id"),
        "name": m.get("name"),
        "partner": m.get("partner"),
        "type": m.get("type"),
        "stage": stage_of(m) + 1,
        "status": s.t,
        "projectedGoLive": iso_d(projected_go_live(m, today)),
    }


def pipeline_summary(mandates: list[dict], today: date, probabilities=DEFAULT_STAGE_PROBABILITIES) -> dict:
    """Same figures as the beta's command centre and forecast (weighted pipeline), in $k and $m."""
    in_flight = [m for m in mandates if stage_of(m) < LIVE_STAGE]
    live = [m for m in mandates if stage_of(m) >= LIVE_STAGE]
    fua_in_flight = sum((to_num(m.get("fua")) or 0) for m in in_flight)
    rev_once_live = sum((rev_k(m) or 0) for m in in_flight)
    weighted = sum((rev_k(m) or 0) * probabilities[stage_of(m)] for m in in_flight)
    lost = 0.0
    behind = []
    for m in in_flight:
        s, r = status(m, today), rev_k(m)
        if s.late and r:
            lost += r / 12 * s.late / 30.4
        if s.late:
            behind.append(
                {
                    "id": m.get("id"),
                    "name": m.get("name"),
                    "daysBehind": s.late,
                    "revenueAtRiskPerMonthK": (r / 12) if r else None,
                }
            )
    by_stage = []
    for i, st in enumerate(STAGES):
        ms = [m for m in mandates if stage_of(m) == i]
        by_stage.append(
            {
                "stage": i + 1,
                "name": st.name,
                "count": len(ms),
                "fuaM": sum((to_num(m.get("fua")) or 0) for m in ms),
                "revenueKPa": sum((rev_k(m) or 0) for m in ms),
            }
        )
    return {
        "asOf": iso_d(today),
        "count": len(mandates),
        "inFlight": len(in_flight),
        "live": len(live),
        "notYetSized": sum(1 for m in in_flight if not ((to_num(m.get("fua")) or 0) > 0)),
        "fuaInFlightM": fua_in_flight,
        "revenueOnceLiveKPa": rev_once_live,
        "liveRevenueKPa": sum((rev_k(m) or 0) for m in live),
        "weightedPipelineKPa": weighted,
        "revenueAtRisk": {
            "perMonthOfDelayK": rev_once_live / 12,
            "lostToSlippageSoFarK": lost,
            "behindPlan": behind,
            "basis": "Revenue at risk = annual revenue / 12 per month of slippage (sized mandates only).",
        },
        "gatesReady": sum(1 for m in in_flight if status(m, today).ready),
        "byStage": by_stage,
        "assumptions": {
            "stageProbabilities": list(probabilities),
            "note": "Stage probabilities are default ASSUMPTIONS from the beta forecast (PROB0), not observed "
            "conversion rates. Stage durations are planning assumptions to be baselined in Q1 2027.",
            "units": "FUA in $m; revenue in $k p.a. (FUA $m × margin bps / 10).",
        },
    }
