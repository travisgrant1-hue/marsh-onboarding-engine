"""Dataverse client: paging, headers, throttling (429 + Retry-After), 5xx retries, errors, logging."""

from __future__ import annotations

import logging

import httpx
import pytest

from app.mpower.client import DataverseClient, MpowerError
from app.mpower.mock import ORG_URL


def test_paging_headers_and_429_retry(dv_client, mock_dv, mapping):
    recs = list(dv_client.iter_records("opportunities", mapping.query_params(), 500))
    assert len(recs) == 5
    # 1 throttled + 3 pages (mock forces 2 records per page)
    assert len(mock_dv.requests) == 4 and dv_client.retries == 1 and dv_client.sleeps == [0.0]
    first = mock_dv.requests[0]
    assert first.headers["OData-MaxVersion"] == "4.0" and first.headers["OData-Version"] == "4.0"
    assert "odata.maxpagesize=500" in first.headers["Prefer"]
    assert "FormattedValue" in first.headers["Prefer"]
    assert first.headers["Authorization"] == "Bearer test-token"
    assert "%24select=" in str(first.url) and "%24filter=" in str(first.url)
    assert "skiptoken=2" in str(mock_dv.requests[2].url)  # followed @odata.nextLink


def _client(handler, **kw):
    sleeps: list[float] = []
    c = DataverseClient(ORG_URL, lambda: "t", transport=httpx.MockTransport(handler), sleep=sleeps.append, **kw)
    return c, sleeps


def test_5xx_retries_with_backoff_then_succeeds():
    calls = {"n": 0}

    def handler(req):
        calls["n"] += 1
        if calls["n"] < 3:
            return httpx.Response(503)
        return httpx.Response(200, json={"value": [{"opportunityid": "a"}]})

    c, sleeps = _client(handler)
    assert list(c.iter_records("opportunities", {})) == [{"opportunityid": "a"}]
    assert calls["n"] == 3 and len(sleeps) == 2 and 1 <= sleeps[0] <= 1.5 and 2 <= sleeps[1] <= 2.5


def test_retry_after_is_honoured_and_retries_are_capped():
    c, sleeps = _client(lambda req: httpx.Response(429, headers={"Retry-After": "7"}), max_retries=2)
    with pytest.raises(MpowerError, match="HTTP 429 after 2 retries"):
        list(c.iter_records("opportunities", {}))
    assert sleeps == [7.0, 7.0]


def test_4xx_is_not_retried():
    c, sleeps = _client(lambda req: httpx.Response(403, json={"error": {"message": "Principal lacks privilege"}}))
    with pytest.raises(MpowerError, match="403 Principal lacks privilege"):
        list(c.iter_records("opportunities", {}))
    assert sleeps == []


def test_network_errors_are_retried():
    calls = {"n": 0}

    def handler(req):
        calls["n"] += 1
        if calls["n"] == 1:
            raise httpx.ConnectTimeout("boom")
        return httpx.Response(200, json={"value": []})

    c, sleeps = _client(handler)
    assert list(c.iter_records("opportunities", {})) == [] and len(sleeps) == 1


def test_next_link_to_another_host_is_refused():
    c, _ = _client(lambda req: httpx.Response(200, json={"value": [], "@odata.nextLink": "https://evil.example/x"}))
    with pytest.raises(MpowerError, match="nextLink"):
        list(c.iter_records("opportunities", {}))


def test_patch_and_id_validation(dv_client, mock_dv):
    mock_dv.throttle_pending = False
    dv_client.patch("opportunities", "5a1e0001-0000-4000-8000-000000000001", {"mi_onboardingstage": 3})
    req = mock_dv.requests[-1]
    assert req.method == "PATCH" and req.headers["If-Match"] == "*"
    assert mock_dv.patches == [("5a1e0001-0000-4000-8000-000000000001", {"mi_onboardingstage": 3})]
    with pytest.raises(MpowerError, match="Invalid record id"):
        dv_client.patch("opportunities", "x) or (1 eq 1", {})


def test_org_url_must_be_https():
    with pytest.raises(MpowerError):
        DataverseClient("http://org.crm6.dynamics.com", lambda: "t")


def test_tokens_never_logged(dv_client, mapping, caplog):
    caplog.set_level(logging.DEBUG)
    list(dv_client.iter_records("opportunities", mapping.query_params()))
    assert "test-token" not in caplog.text and "Bearer" not in caplog.text
    assert "MPOWER GET /api/data/v9.2/opportunities -> 200" in caplog.text
