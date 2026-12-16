"""HTTP API: front-end contract, optimistic concurrency, published v1 endpoints, partner scoping, security."""

from __future__ import annotations

import pytest

from .conftest import put_seed


# ---------------------------------------------------------------- front-end contract
def test_api_config_exact(client):
    r = client.get("/api-config.json")
    assert r.json() == {"mode": "api", "base": "/v1", "source": "MPOWER", "pollSeconds": 15}


def test_meta(client):
    m = client.get("/v1/meta").json()
    assert m["mode"] == "api" and m["source"] == "MPOWER" and m["lastSync"] is None
    assert m["mock"] is True and m["mpowerConfigured"] is False and m["authMode"] == "dev"
    assert any("AUTH_MODE=dev" in w for w in m["warnings"])


def test_web_ui_served(client):
    r = client.get("/")
    assert r.status_code == 200 and "text/html" in r.headers["content-type"] and "onboarding" in r.text.lower()
    assert client.get("/openapi.json").status_code == 200  # FastAPI's live spec
    assert "default-src 'self'" in r.headers["content-security-policy"]


def test_list_put_roundtrip_with_versions(client, seed):
    put_seed(client, seed)
    ms = client.get("/v1/mandates").json()
    assert {m["id"] for m in ms} == {"finlinx", "oxlade", "chesterfields", "futuro"}
    ch = next(m for m in ms if m["id"] == "chesterfields")
    original = next(m for m in seed if m["id"] == "chesterfields")
    assert ch["_version"] == 1
    assert {k: v for k, v in ch.items() if k not in ("id", "_version")} == {
        k: v for k, v in original.items() if k != "id"
    }  # stored exactly as sent


def test_if_match(client, seed):
    put_seed(client, seed)
    body = {k: v for k, v in seed[0].items() if k != "id"}
    r = client.put("/v1/mandates/finlinx", json={**body, "notes": "v2"}, headers={"If-Match": '"1"'})
    assert r.status_code == 200 and r.json()["_version"] == 2 and r.headers["ETag"] == '"2"'
    stale = client.put("/v1/mandates/finlinx", json={**body, "notes": "lost update"}, headers={"If-Match": "1"})
    assert stale.status_code == 409 and stale.headers["ETag"] == '"2"' and stale.json()["error"] == "conflict"
    assert client.get("/v1/mandates/finlinx").json()["notes"] == "v2"
    # no If-Match = last write wins (the beta's existing behaviour)
    assert client.put("/v1/mandates/finlinx", json=body).json()["_version"] == 3
    assert client.delete("/v1/mandates/finlinx", headers={"If-Match": "2"}).status_code == 409
    assert client.delete("/v1/mandates/finlinx", headers={"If-Match": "3"}).status_code == 204
    assert client.get("/v1/mandates/finlinx").status_code == 404
    assert client.delete("/v1/mandates/finlinx").status_code == 404
    # If-Match on a record that no longer exists
    assert client.put("/v1/mandates/finlinx", json=body, headers={"If-Match": "3"}).status_code == 409


def test_body_id_and_version_are_ignored(client):
    r = client.put("/v1/mandates/new-one", json={"id": "other", "_version": 99, "name": "X", "goLive": "2027-05-01"})
    assert r.json()["id"] == "new-one" and r.json()["_version"] == 1


@pytest.mark.parametrize("body", [{"stage": 9}, {"fua": -1}, {"bps": 5000}, {"goLive": "soon"}, {"name": "x" * 301}])
def test_validation(client, body):
    assert client.put("/v1/mandates/bad", json=body).status_code == 422


def test_bad_ids_rejected(client):
    assert client.put("/v1/mandates/has space", json={}).status_code in (404, 422)
    assert client.put("/v1/mandates/-leading", json={}).status_code == 422


def test_body_size_limit(client):
    big = "x" * (2 * 1024 * 1024 + 10)
    assert client.put("/v1/mandates/big", content=big, headers={"content-type": "application/json"}).status_code == 413


def test_comments(client):
    r = client.put(
        "/v1/comments/c1", json={"mid": "chesterfields", "v": 2, "kind": "Comment", "text": "Looks good", "side": "partner"}
    )
    assert r.status_code == 200
    assert client.get("/v1/comments").json() == [
        {"id": "c1", "mid": "chesterfields", "v": 2, "kind": "Comment", "text": "Looks good", "side": "partner"}
    ]


def test_post_create_from_intake(client):
    r = client.post(
        "/v1/mandates",
        json={
            "name": "Acme Advice",
            "type": "IMA",
            "targetGoLive": "2027-07-30",
            "fuaMillions": 120,
            "marginBps": 12,
            "partner": "Acme",
        },
    )
    assert r.status_code == 201
    m = r.json()
    assert m["id"] == "acme-advice" and m["stage"] == 0 and m["fua"] == 120 and m["checks"] == {"0": [1, 0, 0]}
    assert (
        client.post("/v1/mandates", json={"name": "Acme Advice", "type": "IMA", "targetGoLive": "2027-07-30"}).json()["id"]
        == "acme-advice-2"
    )
    assert client.post("/v1/mandates", json={"name": "Bad", "type": "Hedge", "targetGoLive": "2027-07-30"}).status_code == 422


# ---------------------------------------------------------------- published v1 endpoints
def test_status_is_partner_safe(client, seed):
    put_seed(client, seed)
    s = client.get("/v1/mandates/chesterfields/status").json()
    assert s == {
        "id": "chesterfields",
        "name": "Chesterfields Financial Services",
        "partner": "WP Invest",
        "stage": {"number": 5, "name": "Platform set-up"},
        "status": "on_track",
        "expectedGoLive": "2027-02-26",
        "waitingOn": {"party": "partner", "action": "Confirm platform account and adviser access details"},
        "integrations": {"platform": "in_progress", "re": "in_progress", "feed": "not_started", "trade": "not_started"},
        "contact": "Travis Grant",
    }


def test_plan_endpoint(client, seed):
    put_seed(client, seed)
    p = client.get("/v1/mandates/oxlade/plan").json()
    assert p["targetGoLive"] == "2027-11-30" and p["projectedGoLive"] == "2027-11-30"
    assert p["criticalPath"] == [
        "Intake & qualify",
        "Due diligence",
        "Commercials & contracts",
        "Platform & RE setup",
        "Transition & go-live",
    ]
    assert p["floatWeeks"] == 3 and p["stages"][0]["plannedStart"] == "2027-08-10"
    assert p["status"]["outstanding"] == ["Mandate type, FUA and platform confirmed", "Revenue sized (FUA × margin)"]


def test_gate_approval(client, seed):
    put_seed(client, seed)
    r = client.post("/v1/mandates/finlinx/gates/3/approve")  # stage 3 = Commercials & contracts
    assert r.status_code == 409 and r.json()["error"] == "gate_not_ready"
    assert r.json()["outstanding"] == ["Agreement checked against playbook", "Fee schedule and SLA settled"]
    wrong = client.post("/v1/mandates/finlinx/gates/4/approve")
    assert wrong.status_code == 409 and wrong.json()["error"] == "not_current_stage"
    body = {k: v for k, v in seed[0].items() if k != "id"}
    body["checks"]["2"] = [1, 1, 1]
    client.put("/v1/mandates/finlinx", json=body)
    ok = client.post("/v1/mandates/finlinx/gates/3/approve", json={"note": "Signed by Legal"})
    assert ok.status_code == 200
    j = ok.json()
    assert j["approved"] == "Legal sign-off" and j["newStage"] == 4
    assert j["mandate"]["stage"] == 3 and j["mandate"]["approvals"]["2"]["note"] == "Signed by Legal"
    assert j["mandate"]["audit"][-1]["a"] == "Gate approved: Legal sign-off"
    assert client.post("/v1/mandates/finlinx/gates/3/approve").status_code == 409  # already past
    assert client.post("/v1/mandates/finlinx/gates/7/approve").status_code == 422
    assert client.post("/v1/mandates/nope/gates/1/approve").status_code == 404


def test_integration_and_document_updates(client, seed):
    put_seed(client, seed)
    r = client.put(
        "/v1/mandates/chesterfields/integrations/platform",
        json={"status": "connected", "detail": "Model codes loaded", "externalRef": "HUB24-123"},
    )
    assert r.status_code == 200 and r.json()["integ"]["platform"] == 2
    assert r.json()["integRefs"]["platform"]["externalRef"] == "HUB24-123"
    assert client.get("/v1/mandates/chesterfields/status").json()["integrations"]["platform"] == "connected"
    assert client.put("/v1/mandates/chesterfields/integrations/fax", json={"status": "connected"}).status_code == 422
    d = client.patch("/v1/mandates/futuro/documents/agree", json={"status": "executed"})
    assert d.status_code == 200 and d.json()["docs"]["agree"] == 4


def test_pipeline_summary(client, seed):
    put_seed(client, seed)
    s = client.get("/v1/pipeline/summary").json()
    assert s["count"] == 4 and s["fuaInFlightM"] == 1100 and s["revenueOnceLiveKPa"] == 1100
    assert s["weightedPipelineKPa"] == pytest.approx(350)
    assert s["assumptions"]["stageProbabilities"] == [0.1, 0.25, 0.5, 0.7, 0.85, 0.95, 1.0]
    assert s["source"]["system"].startswith("MPOWER") and s["source"]["lastSync"] is None


def test_filters(client, seed):
    put_seed(client, seed)
    ids = lambda q: sorted(m["id"] for m in client.get("/v1/mandates" + q).json())  # noqa: E731
    assert ids("?stage=3") == ["finlinx", "futuro"]
    assert ids("?partner=wp%20invest") == ["chesterfields"]
    assert ids("?status=on_track") == ["chesterfields", "finlinx", "futuro", "oxlade"]


def test_mpower_owned_fields_protected_on_linked_mandates(client):
    client.post("/v1/sync/mpower")
    m = client.get("/v1/mandates/oxlade-financial").json()
    body = {k: v for k, v in m.items() if k not in ("id", "_version")}
    r = client.put(
        "/v1/mandates/oxlade-financial", json={**body, "bps": 25, "goLive": "2027-01-01", "stage": 1, "mpower": {"id": "forged"}}
    )
    assert r.status_code == 200
    j = r.json()
    assert j["bps"] == 10 and j["goLive"] == "2027-11-30" and j["stage"] == 1
    assert j["mpower"]["id"] == "5a1e0002-0000-4000-8000-000000000002"
    assert r.headers["X-MPOWER-Owned-Fields-Kept"] == "bps,goLive"
    # unlinked mandates cannot be linked by a client
    r2 = client.put("/v1/mandates/local", json={"name": "Local", "mpower": {"id": "x"}})
    assert "mpower" not in r2.json()


def test_crm_push(client):
    client.post("/v1/sync/mpower")
    r = client.post("/v1/crm/sync/finlinx-wealth")
    assert r.status_code == 200 and r.json()["pushed"] is False and r.json()["body"]["mi_onboardingstage"] == 1
    client.put("/v1/mandates/unlinked", json={"name": "U"})
    assert client.post("/v1/crm/sync/unlinked").status_code == 409


def test_crm_push_writeback_enabled(make_client):
    c = make_client(mpower_writeback=True)
    c.post("/v1/sync/mpower")
    r = c.post("/v1/crm/sync/finlinx-wealth")
    assert r.json()["pushed"] is True


# ---------------------------------------------------------------- health, headers
def test_health(client):
    assert client.get("/health/live").json() == {"status": "ok"}
    assert client.get("/health/ready").json() == {"status": "ok", "database": "ok"}


def test_security_headers(client):
    h = client.get("/v1/mandates").headers
    assert h["x-content-type-options"] == "nosniff" and h["x-frame-options"] == "DENY"
    assert h["referrer-policy"] == "no-referrer" and h["cache-control"] == "no-store"


def test_cors_locked_to_configured_origins(make_client):
    c = make_client(cors_origins=["https://portal.example"])
    ok = c.options("/v1/mandates", headers={"Origin": "https://portal.example", "Access-Control-Request-Method": "GET"})
    assert ok.headers.get("access-control-allow-origin") == "https://portal.example"
    bad = c.options("/v1/mandates", headers={"Origin": "https://evil.example", "Access-Control-Request-Method": "GET"})
    assert "access-control-allow-origin" not in bad.headers


# ---------------------------------------------------------------- partner scoping (dev headers)
PARTNER = {"X-Dev-Roles": "portal.read", "X-Dev-Partner": "WP Invest"}


def test_partner_scoping_in_dev(client, seed):
    put_seed(client, seed)
    ms = client.get("/v1/mandates", headers=PARTNER).json()
    assert [m["id"] for m in ms] == ["chesterfields"]
    assert "bps" not in ms[0] and "notes" not in ms[0] and "fua" not in ms[0]
    assert client.get("/v1/mandates/chesterfields/status", headers=PARTNER).status_code == 200
    assert client.get("/v1/mandates/finlinx/status", headers=PARTNER).status_code == 404
    assert client.get("/v1/mandates/chesterfields", headers=PARTNER).status_code == 403
    assert client.get("/v1/pipeline/summary", headers=PARTNER).status_code == 403
    assert client.put("/v1/mandates/chesterfields", json={}, headers=PARTNER).status_code == 403
    assert client.get("/v1/mandates", headers={"X-Dev-Roles": "portal.read"}).json() == []  # no claim, nothing


def test_role_checks_in_dev(client, seed):
    put_seed(client, seed)
    ro = {"X-Dev-Roles": "onboarding.read"}
    assert client.get("/v1/mandates", headers=ro).status_code == 200
    assert client.put("/v1/mandates/x", json={}, headers=ro).status_code == 403
    assert client.post("/v1/mandates/finlinx/gates/3/approve", headers=ro).status_code == 403
    assert client.put("/v1/mandates/finlinx/integrations/re", json={"status": "blocked"}, headers=ro).status_code == 403
    assert client.post("/v1/sync/mpower", headers=ro).status_code == 403


def test_dev_auth_refused_in_prod(settings_factory):
    from app.main import create_app

    with pytest.raises(RuntimeError, match="not allowed"):
        create_app(settings_factory(app_env="prod", auth_mode="dev"))
