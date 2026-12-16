"""In-memory mock of the MPOWER Dataverse Web API, used when MOCK_MPOWER=true and in tests.

SAMPLE DATA ONLY. The four opportunities mirror the beta's four sample mandates using only the
facts recorded there (name, partner, licensee, mandate type, FUA, margin, target go-live, owner).
`estimatedvalue` is derived the way the beta's CRM payload derives it (FUA x margin, in $ p.a.).
The fifth opportunity is fictional and exists only so a sync visibly creates a new mandate.
GUIDs are made up. Nothing here comes from MPOWER.

Behaviour that mirrors Dataverse closely enough to exercise the connector:
- GET /api/data/v9.2/opportunities with $select / $filter / $expand; paging through
  @odata.nextLink honouring Prefer: odata.maxpagesize (capped by `force_page_size`, default 2,
  so paging always happens with this small data set);
- the first request returns 429 Too Many Requests with Retry-After: 0 once (service protection);
- choice and lookup columns come with OData FormattedValue annotations;
- PATCH opportunities({id}) updates the record (records each patch for inspection).
"""

from __future__ import annotations

import copy
import json
import re
from urllib.parse import parse_qs, urlsplit

import httpx

ORG_URL = "https://mock-mpower.crm6.dynamics.com"
F = "@OData.Community.Display.V1.FormattedValue"
STATE = {0: "Open", 1: "Won", 2: "Lost"}


def _opp(
    guid: str,
    name: str,
    partner: str,
    lic: str,
    mtype: str,
    fua,
    bps,
    go_live: str,
    *,
    account=None,
    city=None,
    sample_note: str = "Sample data from the beta",
) -> dict:
    est = fua * bps / 10 * 1000 if (fua and bps) else None  # $ p.a., derived like the beta's crmPayload
    return {
        "opportunityid": guid,
        "name": name,
        "estimatedvalue": est,
        "actualvalue": None,
        "estimatedclosedate": None,
        "statecode": 0,
        "statecode" + F: "Open",
        "statuscode": 1,
        "statuscode" + F: "In Progress",
        "stepname": None,
        "msdyn_forecastcategory": None,
        "_ownerid_value": "00000000-0000-4000-8000-0000000000aa",
        "_ownerid_value" + F: "Travis Grant",
        "parentaccountid": {"accountid": guid[:-4] + "acc0", "name": account or name, "address1_city": city},
        "mi_partnerportalname": partner,
        "mi_licensee": lic or None,
        "mi_mandatetype": 100000000,
        "mi_mandatetype" + F: mtype,
        "mi_platform": None,
        "mi_fuamillions": fua,
        "mi_marginbps": bps,
        "mi_targetgolive": go_live,
        "mi_productline": "Managed accounts",
        "mi_onboardingstage": None,
        "mi_onboardingstagename": None,
        "mi_gatestatus": None,
        "mi_lastgateapproved": None,
        "mi_projectedgolive": None,
        "mi_onboardingurl": None,
        "_sample": sample_note,
    }


def sample_opportunities() -> list[dict]:
    return [
        _opp(
            "5a1e0001-0000-4000-8000-000000000001",
            "Finlinx Wealth",
            "Finlinx Wealth",
            "FYG Planners (AR)",
            "Bespoke SMA",
            600,
            10,
            "2027-03-31",
            city="Mackay",
        ),
        _opp(
            "5a1e0002-0000-4000-8000-000000000002",
            "Oxlade Financial",
            "Oxlade Financial",
            "",
            "Bespoke SMA via MDA",
            500,
            10,
            "2027-11-30",
            city="Newstead, Brisbane",
        ),
        _opp(
            "5a1e0003-0000-4000-8000-000000000003",
            "Chesterfields Financial Services",
            "WP Invest",
            "",
            "Bespoke SMA",
            None,
            None,
            "2027-02-26",
        ),
        _opp(
            "5a1e0004-0000-4000-8000-000000000004",
            "Futuro Financial Services",
            "PictureWealth Group",
            "Futuro",
            "Wholesale IMA",
            None,
            None,
            "2027-04-30",
        ),
        _opp(
            "5a1e0005-0000-4000-8000-000000000005",
            "Sample New Opportunity (mock)",
            "Sample Partner (mock)",
            "",
            "Off-the-shelf SMA",
            None,
            None,
            "2027-06-30",
            sample_note="FICTIONAL record so that a sync visibly creates a mandate",
        ),
    ]


class MockDataverse:
    def __init__(self, records: list[dict] | None = None, *, throttle_once: bool = True, force_page_size: int = 2):
        self.records = copy.deepcopy(records if records is not None else sample_opportunities())
        self.throttle_pending = throttle_once
        self.force_page_size = force_page_size
        self.requests: list[httpx.Request] = []
        self.patches: list[tuple[str, dict]] = []
        self.fail_patch_ids: set[str] = set()

    # httpx.MockTransport handler
    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        if not request.headers.get("Authorization", "").startswith("Bearer "):
            return httpx.Response(401, json={"error": {"message": "No token"}})
        if self.throttle_pending:
            self.throttle_pending = False
            return httpx.Response(
                429,
                headers={"Retry-After": "0"},
                json={"error": {"code": "0x80072322", "message": "Number of requests exceeded the limit"}},
            )
        path = urlsplit(str(request.url)).path
        m = re.fullmatch(r"/api/data/v9\.2/opportunities(?:\(([0-9a-fA-F-]{36})\))?", path)
        if not m:
            return httpx.Response(404, json={"error": {"message": "Resource not found"}})
        if request.method == "GET" and not m.group(1):
            return self._list(request)
        if request.method == "PATCH" and m.group(1):
            return self._patch(m.group(1), json.loads(request.content or b"{}"))
        return httpx.Response(405, json={"error": {"message": "Method not allowed"}})

    def _list(self, request: httpx.Request) -> httpx.Response:
        q = parse_qs(urlsplit(str(request.url)).query)
        skip = int(q.get("$skiptoken", ["0"])[0])
        pref = request.headers.get("Prefer", "")
        pm = re.search(r"odata\.maxpagesize=(\d+)", pref)
        size = min(int(pm.group(1)) if pm else 5000, self.force_page_size or 5000)
        if skip == 0:
            self.last_query = {k: v[0] for k, v in q.items()}
        flt = getattr(self, "last_query", {}).get("$filter", "")
        rows = [r for r in self.records if not ("statecode ne 2" in flt and r.get("statecode") == 2)]
        page = rows[skip : skip + size]
        include_fmt = "FormattedValue" in pref
        out = [{k: v for k, v in r.items() if include_fmt or F not in k} for r in page]
        body: dict = {"@odata.context": f"{ORG_URL}/api/data/v9.2/$metadata#opportunities", "value": out}
        if skip + size < len(rows):
            body["@odata.nextLink"] = f"{ORG_URL}/api/data/v9.2/opportunities?$skiptoken={skip + size}"
        return httpx.Response(200, json=body)

    def _patch(self, guid: str, body: dict) -> httpx.Response:
        rec = next((r for r in self.records if r["opportunityid"] == guid), None)
        if rec is None:
            return httpx.Response(404, json={"error": {"message": "Record not found"}})
        if guid in self.fail_patch_ids:
            return httpx.Response(400, json={"error": {"message": "Simulated validation error"}})
        rec.update(body)
        self.patches.append((guid, body))
        return httpx.Response(204)


_shared: MockDataverse | None = None


def shared_mock() -> MockDataverse:
    """One mock per process, so write-backs persist between sync runs while the server is up."""
    global _shared
    if _shared is None:
        _shared = MockDataverse()
    return _shared


def reset_shared_mock() -> None:
    global _shared
    _shared = None
