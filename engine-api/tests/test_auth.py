"""Entra ID bearer-token validation with a locally generated RSA key standing in for Entra's JWKS."""

from __future__ import annotations

import time

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa

from app import auth

from .conftest import put_seed

TENANT = "11111111-2222-3333-4444-555555555555"
AUD = "api://onboarding-engine"
KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
OTHER = rsa.generate_private_key(public_exponent=65537, key_size=2048)


class FakeJwks:
    class _K:
        key = KEY.public_key()

    def get_signing_key_from_jwt(self, token):
        jwt.get_unverified_header(token)  # raises on garbage, like the real client
        return self._K()


def token(key=KEY, **claims):
    now = int(time.time())
    base = {
        "iss": f"https://login.microsoftonline.com/{TENANT}/v2.0",
        "aud": AUD,
        "iat": now,
        "nbf": now,
        "exp": now + 600,
        "tid": TENANT,
        "oid": "user-1",
        "name": "Test User",
    }
    base.update(claims)
    return jwt.encode({k: v for k, v in base.items() if v is not None}, key, algorithm="RS256", headers={"kid": "test"})


@pytest.fixture
def api(make_client, monkeypatch, seed):
    monkeypatch.setattr(auth, "get_jwks_client", lambda tenant: FakeJwks())
    c = make_client(auth_mode="entra", entra_tenant_id=TENANT, entra_audience=AUD)
    # seed with a writer token
    c.headers["Authorization"] = "Bearer " + token(roles=["onboarding.write", "onboarding.read"])
    put_seed(c, seed)
    del c.headers["Authorization"]
    return c


def h(t):
    return {"Authorization": f"Bearer {t}"}


def test_no_token_is_401(api):
    r = api.get("/v1/mandates")
    assert r.status_code == 401 and r.headers["www-authenticate"] == "Bearer"
    assert api.get("/api-config.json").status_code == 200  # public
    assert api.get("/health/live").status_code == 200


@pytest.mark.parametrize(
    "bad",
    [
        lambda: token(key=OTHER, roles=["onboarding.read"]),  # wrong signature
        lambda: token(aud="api://something-else", roles=["onboarding.read"]),
        lambda: token(iss="https://login.microsoftonline.com/other/v2.0", roles=["onboarding.read"]),
        lambda: token(exp=int(time.time()) - 3600, roles=["onboarding.read"]),
        lambda: token(tid="other-tenant", roles=["onboarding.read"]),
        lambda: "not-a-jwt",
    ],
)
def test_invalid_tokens_rejected(api, bad):
    assert api.get("/v1/mandates", headers=h(bad())).status_code == 401


def test_roles_and_scopes(api):
    reader = token(roles=["onboarding.read"])
    assert api.get("/v1/mandates", headers=h(reader)).status_code == 200
    assert api.put("/v1/mandates/x", json={}, headers=h(reader)).status_code == 403
    delegated = token(scp="onboarding.read onboarding.write")  # signed-in user, delegated scopes
    assert api.put("/v1/mandates/x", json={"name": "X"}, headers=h(delegated)).status_code == 200
    v1 = token(iss=f"https://sts.windows.net/{TENANT}/", roles=["onboarding.read"])  # v1 token format accepted
    assert api.get("/v1/mandates", headers=h(v1)).status_code == 200
    approver = token(roles=["gates.approve"])
    assert api.post("/v1/mandates/finlinx/gates/3/approve", headers=h(approver)).status_code == 409  # authorised; not ready
    assert api.get("/v1/meta", headers=h(token(roles=["something.else"]))).status_code == 403


def test_partner_claim_scoping(api):
    partner = token(roles=["portal.read"], extn={"partnerName": "WP Invest"})
    ms = api.get("/v1/mandates", headers=h(partner)).json()
    assert [m["id"] for m in ms] == ["chesterfields"] and "bps" not in ms[0]
    assert api.get("/v1/mandates/futuro/status", headers=h(partner)).status_code == 404
    flat_claim = token(roles=["portal.read"], **{"extn.partnerName": "PictureWealth Group"})
    assert [m["id"] for m in api.get("/v1/mandates", headers=h(flat_claim)).json()] == ["futuro"]
    meta = api.get("/v1/meta", headers=h(partner)).json()
    assert meta["authMode"] == "entra" and meta["warnings"] == [
        "MOCK_MPOWER=true: pipeline data comes from a built-in SAMPLE, not from MPOWER."
    ]
