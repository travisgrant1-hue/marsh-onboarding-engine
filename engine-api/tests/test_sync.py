"""MPOWER sync against the mock: create, update, ownership rules, linking, retries, paging, errors, dry run, write-back."""

from __future__ import annotations

import httpx
import pytest

from app.mpower.client import DataverseClient
from app.mpower.mock import ORG_URL, MockDataverse
from app.mpower.sync import run_sync

from .conftest import TODAY, put_seed

FINLINX = "5a1e0001-0000-4000-8000-000000000001"


@pytest.fixture
def env(make_client, mapping):
    """(api client, settings, run) where run(mock, **kw) performs a sync against that mock."""

    def setup(**settings_kw):
        api = make_client(**settings_kw)
        settings = api.app.state.settings

        def run(mock: MockDataverse, **kw):
            c = DataverseClient(ORG_URL, lambda: "t", transport=httpx.MockTransport(mock), sleep=lambda s: None)
            out = run_sync(settings, mapping, client=c, today=TODAY, **kw)
            out["_retries"] = c.retries
            return out

        return api, settings, run

    return setup


def docs(api):
    return {m["id"]: m for m in api.get("/v1/mandates").json()}


def test_first_sync_creates_mandates_at_stage_0(env):
    api, _, run = env()
    mock = MockDataverse()
    r = run(mock)
    assert (r["status"], r["pulled"], r["created"], r["updated"], r["errors"]) == ("ok", 5, 5, 0, [])
    assert r["_retries"] == 1  # one 429 from the mock, retried
    assert len(mock.requests) == 4  # throttled + 3 pages
    d = docs(api)
    f = d["finlinx-wealth"]
    assert f["stage"] == 0 and f["fua"] == 600 and f["bps"] == 10 and f["goLive"] == "2027-03-31"
    assert f["type"] == "Bespoke SMA" and f["lic"] == "FYG Planners (AR)" and f["owner"] == "Travis Grant"
    assert f["loc"] == "Mackay"
    assert f["audit"][0]["a"] == "Created from MPOWER opportunity"
    assert f["mpower"]["id"] == FINLINX and f["mpower"]["estimatedValue"] == 600000
    assert f["mpower"]["owned"] == ["name", "partner", "lic", "type", "plat", "fua", "bps", "goLive", "owner"]
    assert {"syncedAt", "forecastCategory"} <= set(f["mpower"])
    assert d["chesterfields-financial-services"]["partner"] == "WP Invest"
    assert "sample-new-opportunity-mock" in d
    runs = api.get("/v1/sync/runs").json()
    assert runs[0]["status"] == "ok" and runs[0]["created"] == 5


def test_second_sync_is_idempotent(env):
    api, _, run = env()
    mock = MockDataverse()
    run(mock)
    versions = {k: v["_version"] for k, v in docs(api).items()}
    r = run(mock)
    assert (r["created"], r["updated"], r["unchanged"]) == (0, 0, 5)
    assert {k: v["_version"] for k, v in docs(api).items()} == versions  # no needless version bumps


def test_mpower_owns_pipeline_fields_engine_owns_workflow(env):
    api, _, run = env()
    mock = MockDataverse()
    run(mock)
    # The engine moves Finlinx on: workflow fields change, and someone edits FUA locally (it will be kept from MPOWER).
    f = docs(api)["finlinx-wealth"]
    body = {
        **{k: v for k, v in f.items() if k not in ("id", "_version")},
        "stage": 2,
        "notes": "Engine note",
        "checks": {"0": [1, 1, 1], "1": [1, 1, 1], "2": [1, 0, 0]},
        "models": [{"v": 1}],
        "fua": 999,
    }
    r = api.put("/v1/mandates/finlinx-wealth", json=body, headers={"If-Match": str(f["_version"])})
    assert r.status_code == 200 and r.json()["fua"] == 600  # MPOWER-owned field kept
    assert r.headers["X-MPOWER-Owned-Fields-Kept"] == "fua"
    # MPOWER changes the FUA and margin
    rec = next(x for x in mock.records if x["opportunityid"] == FINLINX)
    rec["mi_fuamillions"], rec["mi_marginbps"] = 650, 11
    res = run(mock)
    assert res["updated"] == 1 and res["changes"][0]["fields"] == {"fua": [600, 650], "bps": [10, 11]}
    f = docs(api)["finlinx-wealth"]
    assert (f["fua"], f["bps"]) == (650, 11)
    assert (f["stage"], f["notes"], f["models"]) == (2, "Engine note", [{"v": 1}])  # untouched
    assert f["checks"]["2"] == [1, 0, 0]
    assert f["audit"][-1]["a"] == "Updated from MPOWER: fua 600 → 650; bps 10 → 11"


def test_blank_go_live_in_mpower_keeps_engine_date(env):
    api, _, run = env()
    mock = MockDataverse()
    run(mock)
    rec = next(x for x in mock.records if x["opportunityid"] == FINLINX)
    rec["mi_targetgolive"] = None
    rec["mi_fuamillions"] = None  # blank FUA *does* clear (MPOWER is the source of truth)
    run(mock)
    f = docs(api)["finlinx-wealth"]
    assert f["goLive"] == "2027-03-31" and f["fua"] is None


def test_links_existing_beta_mandates_by_name(env, seed):
    api, _, run = env()
    put_seed(api, seed)
    r = run(MockDataverse())
    assert (r["created"], r["updated"]) == (1, 4)
    d = docs(api)
    assert set(d) == {"finlinx", "oxlade", "chesterfields", "futuro", "sample-new-opportunity-mock"}
    assert d["chesterfields"]["stage"] == 4 and d["chesterfields"]["models"]  # beta workflow kept
    assert d["chesterfields"]["mpower"]["id"].startswith("5a1e0003")
    assert d["chesterfields"]["audit"][-1]["a"] == "Linked to MPOWER opportunity"
    assert d["finlinx"]["audit"][-1]["a"] == "Linked to MPOWER opportunity"  # same values: nothing else changed


def test_errors_are_isolated_per_record(env):
    api, _, run = env()
    mock = MockDataverse()
    mock.records[1]["mi_fuamillions"] = "five hundred"
    mock.records[3]["mi_mandatetype@OData.Community.Display.V1.FormattedValue"] = "Crypto fund"
    r = run(mock)
    assert r["status"] == "partial" and r["created"] == 3 and len(r["errors"]) == 2
    assert "not a number" in r["errors"][0]["error"] and r["errors"][0]["name"] == "Oxlade Financial"
    assert "oxlade-financial" not in docs(api)


def test_pull_failure_is_recorded_not_raised(env):
    api, _, run = env()

    class Down(MockDataverse):
        def __call__(self, request):
            return httpx.Response(500)

    r = run(Down())
    assert r["status"] == "failed" and r["errors"][0]["stage"] == "pull" and "HTTP 500" in r["errors"][0]["error"]
    assert api.get("/v1/meta").json()["lastSync"]["status"] == "failed"


def test_dry_run_writes_nothing(env):
    api, _, run = env(mpower_writeback=True)
    mock = MockDataverse()
    r = run(mock, dry_run=True)
    assert r["dryRun"] and r["created"] == 5 and api.get("/v1/mandates").json() == []
    assert [c["action"] for c in r["changes"]] == ["created"] * 5
    assert mock.patches == []


def test_write_back_pushes_only_engine_owned_fields(env, seed):
    api, settings, run = env(mpower_writeback=True)
    put_seed(api, seed)
    mock = MockDataverse()
    r = run(mock)
    assert r["writtenBack"] == 5 and len(mock.patches) == 5
    body = dict(mock.patches)["5a1e0003-0000-4000-8000-000000000003"]  # Chesterfields, stage index 4
    assert body == {
        "mi_onboardingstage": 5,
        "mi_onboardingstagename": "Platform & RE setup",
        "mi_gatestatus": "On plan",
        "mi_lastgateapproved": "Investment approval",
        "mi_projectedgolive": "2027-02-26",
        "mi_onboardingurl": "https://onboarding.example/#m-chesterfields",
    }
    assert not {"mi_fuamillions", "mi_marginbps", "estimatedvalue", "name"} & set(body)
    r2 = run(mock)  # nothing changed -> nothing re-sent
    assert r2["writtenBack"] == 0 and len(mock.patches) == 5


def test_write_back_errors_are_isolated(env, seed):
    api, _, run = env(mpower_writeback=True)
    mock = MockDataverse()
    mock.fail_patch_ids = {FINLINX}
    r = run(mock)
    assert r["status"] == "partial" and r["writtenBack"] == 4
    assert r["errors"] == [
        {
            "stage": "writeback",
            "mandateId": "finlinx-wealth",
            "mpowerId": FINLINX,
            "error": "PATCH /api/data/v9.2/opportunities(5a1e0001-0000-4000-8000-000000000001): "
            "HTTP 400 Simulated validation error",
        }
    ]


def test_sync_endpoint_uses_shared_mock(client):
    r = client.post("/v1/sync/mpower")
    assert r.status_code == 200 and r.json()["created"] == 5 and r.json()["retries"] == 1
    assert client.post("/v1/sync/mpower?dryRun=true").json()["dryRun"] is True
    assert client.get("/v1/meta").json()["lastSync"]["dryRun"] is True


def test_sync_endpoint_503_when_not_configured(make_client):
    c = make_client(mock_mpower=False)
    assert c.post("/v1/sync/mpower").status_code == 503
    assert c.get("/v1/meta").json()["mpowerConfigured"] is False
