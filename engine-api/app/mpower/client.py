"""Dataverse Web API (v9.2) client for MPOWER, Marsh's Dynamics 365 CRM.

- Authentication: OAuth 2.0 client credentials with MSAL (an Entra ID app registration
  that is also a Dataverse *application user* with a least-privilege security role).
  Client secret OR certificate. Scope: "{orgUrl}/.default". MSAL caches the token in memory.
- Reads: GET {org}/api/data/v9.2/opportunities with $select / $filter / $expand, follows
  @odata.nextLink, Prefer: odata.maxpagesize and formatted-value annotations.
- Writes: PATCH {org}/api/data/v9.2/opportunities({id}) (write-back of onboarding fields only).
- Resilience: timeouts; retries with exponential back-off on 429 and 5xx (honouring Retry-After,
  which Dataverse sends under its service protection limits) and on network errors.
- Logging: method, path and status only. Tokens, secrets and record contents are never logged.
"""

from __future__ import annotations

import logging
import random
import re
import time
from collections.abc import Callable, Iterator
from typing import Any
from urllib.parse import urlsplit

import httpx

log = logging.getLogger("engine.mpower.client")

ANNOTATIONS = 'odata.include-annotations="OData.Community.Display.V1.FormattedValue"'
_GUID = re.compile(r"^[0-9a-fA-F-]{36}$")


class MpowerError(RuntimeError):
    pass


class MsalTokenProvider:
    """Client-credentials token for Dataverse. Use a certificate in production where possible."""

    def __init__(
        self,
        tenant_id: str,
        client_id: str,
        org_url: str,
        *,
        client_secret: str | None = None,
        cert_path: str | None = None,
        cert_thumbprint: str | None = None,
    ):
        import msal  # imported here so tests and mock mode don't need network-capable MSAL set-up

        if client_secret:
            credential: Any = client_secret
        elif cert_path and cert_thumbprint:
            with open(cert_path, encoding="utf-8") as f:
                credential = {"private_key": f.read(), "thumbprint": cert_thumbprint}
        else:
            raise MpowerError("MPOWER credentials missing: set a client secret or a certificate")
        self._app = msal.ConfidentialClientApplication(
            client_id, authority=f"https://login.microsoftonline.com/{tenant_id}", client_credential=credential
        )
        self._scopes = [org_url.rstrip("/") + "/.default"]

    def __call__(self) -> str:
        result = self._app.acquire_token_for_client(scopes=self._scopes)  # served from MSAL's cache when valid
        if "access_token" not in result:
            # error / error_description contain no secrets
            raise MpowerError(f"Token request failed: {result.get('error')}: {result.get('error_description', '')[:200]}")
        return result["access_token"]


class DataverseClient:
    def __init__(
        self,
        org_url: str,
        token_provider: Callable[[], str],
        *,
        api_version: str = "v9.2",
        timeout: float = 30.0,
        max_retries: int = 5,
        transport: httpx.BaseTransport | None = None,
        sleep: Callable[[float], None] = time.sleep,
    ):
        parts = urlsplit(org_url)
        if parts.scheme != "https" or not parts.netloc:
            raise MpowerError("MPOWER org URL must be https://{org}.crm6.dynamics.com")
        self.base = f"https://{parts.netloc}/api/data/{api_version}/"
        self._token = token_provider
        self._max_retries = max_retries
        self._sleep = sleep
        self.retries = 0  # count of retried requests (for sync-run reporting and tests)
        self._http = httpx.Client(
            timeout=httpx.Timeout(timeout, connect=10.0),
            transport=transport,
            headers={
                "Accept": "application/json",
                "OData-MaxVersion": "4.0",
                "OData-Version": "4.0",
                "User-Agent": "marsh-onboarding-engine/1.0",
            },
        )

    def close(self) -> None:
        self._http.close()

    # ------------------------------------------------------------ core request with retries
    def _request(self, method: str, url: str, **kw) -> httpx.Response:
        base_headers = kw.pop("headers", None) or {}
        attempt = 0
        while True:
            headers = {**base_headers, "Authorization": f"Bearer {self._token()}"}
            try:
                r = self._http.request(method, url, headers=headers, **kw)
            except httpx.TransportError as e:
                if attempt >= self._max_retries:
                    raise MpowerError(f"{method} {urlsplit(url).path}: network error {type(e).__name__}") from None
                self._backoff(attempt, None, f"network error {type(e).__name__}")
                attempt += 1
                continue
            log.info("MPOWER %s %s -> %s", method, urlsplit(url).path, r.status_code)
            if r.status_code == 429 or r.status_code >= 500:
                if attempt >= self._max_retries:
                    raise MpowerError(f"{method} {urlsplit(url).path}: HTTP {r.status_code} after {attempt} retries")
                self._backoff(attempt, r.headers.get("Retry-After"), f"HTTP {r.status_code}")
                attempt += 1
                continue
            if r.status_code >= 400:
                raise MpowerError(f"{method} {urlsplit(url).path}: HTTP {r.status_code} {_error_text(r)}")
            return r

    def _backoff(self, attempt: int, retry_after: str | None, why: str) -> None:
        self.retries += 1
        try:
            wait = float(retry_after) if retry_after is not None else None
        except ValueError:
            wait = None
        if wait is None:
            wait = min(60.0, 2.0**attempt) + random.uniform(0, 0.5)  # noqa: S311 - jitter, not security
        log.warning("MPOWER %s; retrying in %.1fs (attempt %d of %d)", why, wait, attempt + 1, self._max_retries)
        self._sleep(min(wait, 300.0))

    # ------------------------------------------------------------ operations
    def iter_records(self, entity_set: str, params: dict[str, str], page_size: int = 500) -> Iterator[dict]:
        """Yield every record, following @odata.nextLink until the last page."""
        headers = {"Prefer": f"{ANNOTATIONS},odata.maxpagesize={page_size}"}
        url: str | None = self.base + entity_set
        first = True
        pages = 0
        while url:
            r = self._request("GET", url, params=params if first else None, headers=dict(headers))
            first = False
            pages += 1
            body = r.json()
            yield from body.get("value", [])
            url = body.get("@odata.nextLink")
            if url and not url.startswith(self.base):
                raise MpowerError("Unexpected nextLink host")  # never send our token elsewhere
            if pages > 10_000:
                raise MpowerError("Paging did not terminate")

    def patch(self, entity_set: str, record_id: str, body: dict) -> None:
        if not _GUID.match(record_id):
            raise MpowerError("Invalid record id")
        self._request(
            "PATCH",
            f"{self.base}{entity_set}({record_id})",
            json=body,
            headers={"Content-Type": "application/json", "If-Match": "*"},  # update only, never create
        )


def _error_text(r: httpx.Response) -> str:
    try:
        return str(r.json().get("error", {}).get("message", ""))[:300]
    except Exception:  # noqa: BLE001
        return ""
