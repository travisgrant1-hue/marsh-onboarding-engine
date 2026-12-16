"""Reference data ported verbatim from the beta front end (web/index.html).

If the beta changes any of these, change them here too; tests/test_parity_js.py
compares the two implementations directly when Node.js is available.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Stage:
    name: str  # STAGES[i].n
    short: str  # STAGES[i].s
    gate: str
    owner: str
    checks: tuple[str, str, str]


STAGES: tuple[Stage, ...] = (
    Stage(
        "Intake & qualify",
        "Intake",
        "Go / no-go",
        "Group Onboarding",
        ("Brief captured in the engine", "Mandate type, FUA and platform confirmed", "Revenue sized (FUA × margin)"),
    ),
    Stage(
        "Due diligence",
        "DD",
        "DD sign-off",
        "Risk & Compliance",
        ("AFSL / AR status verified", "Conflicts and adviser capability reviewed", "Cyber and data posture checked"),
    ),
    Stage(
        "Commercials & contracts",
        "Contracts",
        "Legal sign-off",
        "Legal",
        ("Term sheet agreed", "Agreement checked against playbook", "Fee schedule and SLA settled"),
    ),
    Stage(
        "Investment design",
        "Investment",
        "Investment approval",
        "Investments",
        ("SAA and model construction agreed", "Manager selection confirmed", "IAC terms of reference set"),
    ),
    Stage(
        "Platform & RE setup",
        "Platform",
        "Platform confirmation",
        "Operations",
        ("Model codes loaded on platform", "RE / PDS and menu updated", "Data feeds tested"),
    ),
    Stage(
        "Transition & go-live",
        "Go-live",
        "Go-live sign-off",
        "Group Onboarding",
        ("CGT-aware transition plan approved", "Adviser and client comms sent", "First trades confirmed"),
    ),
    Stage(
        "First 90 days",
        "90 days",
        "90-day review",
        "Distribution",
        ("IAC cadence running", "Monthly portfolio update issued", "Referral plays agreed"),
    ),
)

LIVE_STAGE = 6  # stage index (0-based) at which a mandate is live

# Planned stage durations in weeks, per mandate type (planning assumptions, to be baselined in Q1 2027)
TYPES: dict[str, tuple[int, ...]] = {
    "Bespoke SMA": (1, 2, 4, 3, 4, 3, 13),
    "Bespoke SMA via MDA": (1, 2, 6, 3, 4, 3, 13),
    "Off-the-shelf SMA": (1, 1, 2, 1, 2, 2, 13),
    "IMA": (1, 2, 4, 2, 3, 2, 13),
    "Wholesale IMA": (1, 2, 6, 1, 2, 2, 13),
}
DEFAULT_TYPE = "Bespoke SMA"

# Partner-facing stage names and "what we need from you"
PSTAGE = ("Getting started", "Checks", "Agreements", "Portfolio design", "Platform set-up", "Go-live", "First 90 days")
PASK = (
    "Share practice details, FUA and platform",
    "Complete the due diligence questionnaire",
    "Review and sign the agreement",
    "Confirm model preferences and asset allocation",
    "Confirm platform account and adviser access details",
    "Approve client communications and transition timing",
    "Join the first investment committee meeting",
)

# Integrations (CONN in the beta). ext=True means visible to partners.
CONNECTORS: dict[str, bool] = {
    "crm": False,
    "platform": True,
    "re": True,
    "feed": True,
    "trade": True,
    "docs": False,
    "asic": False,
}
# Integration status values: index stored in doc.integ[system]
INTEGRATION_STATUSES = ("not_started", "in_progress", "connected", "blocked")
INTEGRATION_LABELS = ("Not started", "In progress", "Connected", "Blocked")

# Default stage probabilities for the weighted pipeline (PROB0 in the beta). ASSUMPTIONS, not data.
DEFAULT_STAGE_PROBABILITIES = (0.10, 0.25, 0.50, 0.70, 0.85, 0.95, 1.0)

ESCALATE_TO = ("", "the gate owner’s manager", "the Head of Wealth Management")

CPI_ASSUMED = 2.5  # % p.a., illustrative, used by the CGT reform calculation
