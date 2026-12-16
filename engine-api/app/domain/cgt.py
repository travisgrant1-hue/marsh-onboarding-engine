"""CGT estimates for a portfolio transition — port of cgt() and cgtReform() from the beta.

Illustrative estimates for planning a transition, not tax advice. Holdings rows are
[name, asset class, market value, cost base, held 12 months+ (1/0), in-specie (1/0)].

- cgt(): today's rules. Capital losses offset non-discount gains first, then discount
  gains; the discount applies to assets held 12 months or more.
- cgt_reform(): sales on or after 1 July 2027. For individuals and trusts the gain to
  1 July 2027 keeps today's rules; growth after 1 July 2027 is taxed on an indexed cost
  base with a 30% minimum rate. Super funds and companies are unchanged.
  (Policy as modelled in the beta, hand-checked against ATO material on 16 Dec 2026.)
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .stages import CPI_ASSUMED


@dataclass(frozen=True)
class InvestorType:
    name: str
    disc: float  # CGT discount
    rates: tuple[int, ...] | None = None  # marginal rates offered (individuals / trusts)
    medicare: float = 0.0
    fixed: float | None = None  # fixed rate (super, company)
    reform: bool = False  # moved onto indexation by the 1 July 2027 reform


INV: dict[str, InvestorType] = {
    "individual": InvestorType("Individual", 0.5, (0, 16, 30, 37, 45), medicare=2, reform=True),
    "trust": InvestorType("Trust (distributed to individuals)", 0.5, (0, 16, 30, 37, 45), medicare=2, reform=True),
    "smsf": InvestorType("Super fund, accumulation", 1 / 3, fixed=15),
    "pension": InvestorType("Super fund, retirement phase", 0, fixed=0),
    "company": InvestorType("Company", 0, fixed=30),
}


def _rate(inv: InvestorType, marginal: float | None) -> float:
    if inv.fixed is not None:
        return inv.fixed
    return (marginal + inv.medicare) if marginal else 0


def cgt(rows: list[list[Any]], t: dict) -> dict:
    nd = d = loss = 0.0
    for r in rows:
        v, c, held = r[2], r[3], r[4]
        g = v - c
        if g < 0:
            loss += -g
        elif held:
            d += g
        else:
            nd += g
    rem = loss
    use_nd = min(rem, nd)
    nd -= use_nd
    rem -= use_nd
    use_d = min(rem, d)
    d -= use_d
    rem -= use_d
    inv = INV[t.get("inv", "individual")]
    net = nd + d * (1 - inv.disc)
    rate = _rate(inv, t.get("rate"))
    gross = sum(max(0, r[2] - r[3]) for r in rows)
    return {"gross": gross, "loss": loss, "net": net, "tax": net * rate / 100, "carry": rem, "rate": rate}


def cgt_reform(rows: list[list[Any]], t: dict) -> dict:
    inv = INV[t.get("inv", "individual")]
    if not inv.reform:
        r = cgt(rows, t)
        return {**r, "pre": r["tax"], "post": 0, "postTax": 0}
    g = t.get("g", 2) / 100  # growth from 1 July 2027 to sale
    idx = 1 + CPI_ASSUMED / 100 * t.get("mo", 3) / 12  # months of indexation at assumed CPI
    pre_rows = [[r[0], r[1], r[2] / (1 + g), r[3], r[4], r[5] if len(r) > 5 else 0] for r in rows]
    p = cgt(pre_rows, t)
    post = 0.0
    for r in rows:
        mv = r[2] / (1 + g)
        post += r[2] - mv * idx
    marginal = t.get("rate")
    rate = max((marginal + inv.medicare) if marginal else 0, 30)
    post_tax = max(0, post) * rate / 100
    return {"tax": p["tax"] + post_tax, "pre": p["tax"], "post": max(0, post), "postTax": post_tax, "rate": rate}
