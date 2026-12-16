"""Inbound authentication and authorisation with Microsoft Entra ID.

Callers send `Authorization: Bearer <access token>` issued by Entra ID for this API.
We validate the signature against Entra's published keys (JWKS), the audience, the
issuer (v1 or v2 token format for the configured tenant) and the expiry, then read
permissions from `roles` (application permissions, e.g. MPOWER / Power Automate,
platform connectors) and `scp` (delegated permissions for signed-in users).

Permissions (defined as app roles / scopes on the Entra app registration):
  onboarding.read, onboarding.write, gates.approve, integrations.write, portal.read

Partner scoping (ASSUMPTION to confirm with Marsh Identity): partner users are Entra B2B
guests holding only `portal.read`, and their token carries the partner organisation's
name in a claim (default `extn.partnerName`, a directory extension attribute surfaced
through optional claims / claims mapping). A portal-only caller sees only mandates whose
`partner` field equals that claim (case-insensitive). No claim -> no mandates.

AUTH_MODE=dev disables all of this for local use and is refused when APP_ENV=prod.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from functools import lru_cache

import jwt
from fastapi import Depends, HTTPException, Request, status

from .config import Settings, get_settings

log = logging.getLogger("engine.auth")

SCOPES = ("onboarding.read", "onboarding.write", "gates.approve", "integrations.write", "portal.read")
INTERNAL_READ = "onboarding.read"
PORTAL_READ = "portal.read"


@dataclass
class Principal:
    subject: str
    name: str
    roles: set[str] = field(default_factory=set)
    partner: str | None = None
    dev: bool = False

    def has(self, scope: str) -> bool:
        return scope in self.roles

    @property
    def is_partner_only(self) -> bool:
        """True for portal callers who must be limited to their own partner's mandates."""
        return PORTAL_READ in self.roles and INTERNAL_READ not in self.roles

    def can_see(self, doc: dict) -> bool:
        if not self.is_partner_only:
            return True
        return bool(self.partner) and str(doc.get("partner") or "").strip().casefold() == self.partner.strip().casefold()


@lru_cache(maxsize=4)
def get_jwks_client(tenant_id: str) -> jwt.PyJWKClient:
    # Keys are cached in memory and refreshed when an unknown key id appears.
    return jwt.PyJWKClient(
        f"https://login.microsoftonline.com/{tenant_id}/discovery/v2.0/keys", cache_keys=True, lifespan=3600, timeout=10
    )


def _claim(claims: dict, path: str):
    if path in claims:
        return claims[path]
    cur = claims
    for part in path.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return None
        cur = cur[part]
    return cur


def validate_token(token: str, settings: Settings) -> Principal:
    if not settings.entra_tenant_id or not settings.entra_audience:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "Authentication is not configured")
    tenant = settings.entra_tenant_id
    try:
        key = get_jwks_client(tenant).get_signing_key_from_jwt(token).key
        claims = jwt.decode(
            token,
            key,
            algorithms=["RS256"],
            audience=settings.entra_audience,
            issuer=[f"https://login.microsoftonline.com/{tenant}/v2.0", f"https://sts.windows.net/{tenant}/"],
            options={"require": ["exp", "iat", "aud", "iss"]},
            leeway=60,
        )
    except jwt.PyJWTError as e:
        # Never log the token itself.
        log.info("Rejected bearer token: %s", type(e).__name__)
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED, "Invalid or expired token", headers={"WWW-Authenticate": "Bearer"}
        ) from None
    if claims.get("tid") and claims["tid"] != tenant:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Wrong tenant", headers={"WWW-Authenticate": "Bearer"})
    roles = set(claims.get("roles") or []) | set(str(claims.get("scp") or "").split())
    partner = _claim(claims, settings.entra_partner_claim)
    return Principal(
        subject=str(claims.get("oid") or claims.get("sub") or "unknown"),
        name=str(claims.get("name") or claims.get("preferred_username") or claims.get("azp") or claims.get("appid") or "app"),
        roles={r for r in roles if r in SCOPES},
        partner=str(partner) if partner else None,
    )


def current_principal(request: Request, settings: Settings = Depends(get_settings)) -> Principal:
    if settings.auth_mode == "dev":
        # Local development only. Optional headers let a developer preview partner scoping.
        roles = request.headers.get("X-Dev-Roles")
        return Principal(
            subject="dev-user",
            name=request.headers.get("X-Dev-User", "Developer (AUTH_MODE=dev)"),
            roles=set(roles.split(",")) & set(SCOPES) if roles else set(SCOPES),
            partner=request.headers.get("X-Dev-Partner"),
            dev=True,
        )
    auth = request.headers.get("Authorization", "")
    if not auth.lower().startswith("bearer "):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Bearer token required", headers={"WWW-Authenticate": "Bearer"})
    return validate_token(auth[7:].strip(), settings)


def require(*any_of: str):
    """Dependency: the caller must hold at least one of the given permissions."""

    def _dep(p: Principal = Depends(current_principal)) -> Principal:
        if not any(p.has(s) for s in any_of):
            raise HTTPException(status.HTTP_403_FORBIDDEN, f"Requires one of: {', '.join(any_of)}")
        return p

    return _dep
