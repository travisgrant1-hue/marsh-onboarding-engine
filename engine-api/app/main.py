"""FastAPI application: wiring only (settings, logging, database, middleware, routers, web UI).

Run locally:  uvicorn app.main:app --reload
"""

from __future__ import annotations

import contextlib
import logging

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from . import __version__
from .config import Settings, get_settings
from .db import init_db
from .mpower import scheduler
from .mpower.mapping import Mapping
from .routers import mandates, system

log = logging.getLogger("engine")

MAX_BODY_BYTES = 2 * 1024 * 1024
CSP = (
    "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline' "
    "https://fonts.googleapis.com; font-src 'self' https://fonts.gstatic.com; img-src 'self' data:; "
    "connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
)

DESCRIPTION = """
API for the **Group Onboarding Engine** (Marsh Investments, Australia).

* **MPOWER** (Marsh's Microsoft 365 / Dynamics 365 CRM) is the source of truth for pipeline and
  revenue fields; the engine owns the onboarding workflow (stages, gates, documents, models, trades).
* Authentication: Microsoft Entra ID bearer tokens. Permissions: `onboarding.read`, `onboarding.write`,
  `gates.approve`, `integrations.write`, `portal.read` (partners: own mandates only, partner-safe views).
* Stage numbering: mandate documents store a **0-based** `stage` (0..6) exactly as the web UI does;
  API paths and summaries use **1-based** stage numbers (1..7).
* Units: FUA in $ millions; margin in basis points; revenue in $k p.a. (FUA × bps / 10).
"""


def _configure_logging(settings: Settings) -> None:
    logging.basicConfig(level=settings.log_level.upper(), format="%(asctime)s %(levelname)s %(name)s %(message)s", force=True)
    for noisy in ("httpx", "httpx2", "httpcore", "msal"):  # these can log URLs and headers at DEBUG
        logging.getLogger(noisy).setLevel(logging.WARNING)


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    _configure_logging(settings)
    if settings.auth_mode == "dev":
        if settings.app_env == "prod":
            raise RuntimeError("AUTH_MODE=dev is not allowed when APP_ENV=prod")
        log.warning("=" * 78)
        log.warning("AUTH_MODE=dev - AUTHENTICATION IS DISABLED. Local development only.")
        log.warning("=" * 78)
    if settings.mock_mpower:
        log.warning("MOCK_MPOWER=true - MPOWER data is a built-in SAMPLE, not live CRM data")

    init_db(settings.db_url)
    mapping = Mapping.load(settings.mpower_mapping_file)

    @contextlib.asynccontextmanager
    async def lifespan(app: FastAPI):
        task = scheduler.start(settings, mapping)
        yield
        if task:
            task.cancel()
            with contextlib.suppress(BaseException):
                await task

    app = FastAPI(
        title="Marsh Investments Group Onboarding Engine API", version=__version__, description=DESCRIPTION, lifespan=lifespan
    )
    app.state.settings = settings
    app.state.mapping = mapping
    app.dependency_overrides[get_settings] = lambda: settings

    # ------------------------------------------------------------ middleware
    @app.middleware("http")
    async def guard_and_headers(request: Request, call_next):
        cl = request.headers.get("content-length")
        if cl and cl.isdigit() and int(cl) > MAX_BODY_BYTES:
            return JSONResponse(status_code=413, content={"error": "too_large", "message": "Request body too large"})
        response = await call_next(request)
        h = response.headers
        h.setdefault("X-Content-Type-Options", "nosniff")
        h.setdefault("X-Frame-Options", "DENY")
        h.setdefault("Referrer-Policy", "no-referrer")
        h.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        h.setdefault("Cross-Origin-Opener-Policy", "same-origin")
        if not request.url.path.startswith(("/docs", "/redoc")):  # Swagger UI loads its assets from a CDN
            h.setdefault("Content-Security-Policy", CSP)
        if request.url.path.startswith(("/v1", "/api-config.json")):
            h.setdefault("Cache-Control", "no-store")
        if settings.app_env == "prod":
            h.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
        return response

    if settings.cors_origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=settings.cors_origins,
            allow_credentials=False,
            allow_methods=["GET", "PUT", "POST", "PATCH", "DELETE"],
            allow_headers=["Authorization", "Content-Type", "If-Match"],
            expose_headers=["ETag"],
        )

    # ------------------------------------------------------------ errors: {error, message, ...}
    @app.exception_handler(HTTPException)
    async def http_error(_: Request, exc: HTTPException):
        code = {
            400: "bad_request",
            401: "unauthorised",
            403: "forbidden",
            404: "not_found",
            409: "conflict",
            413: "too_large",
            502: "upstream_error",
            503: "unavailable",
        }.get(exc.status_code, "error")
        return JSONResponse(
            status_code=exc.status_code,
            headers=getattr(exc, "headers", None),
            content={"error": code, "message": exc.detail, "detail": exc.detail},
        )

    @app.exception_handler(RequestValidationError)
    async def validation_error(_: Request, exc: RequestValidationError):
        errs = [{"loc": e.get("loc"), "msg": e.get("msg"), "type": e.get("type")} for e in exc.errors()]
        return JSONResponse(
            status_code=422, content={"error": "validation_error", "message": "Request failed validation", "detail": errs}
        )

    # ------------------------------------------------------------ routes
    app.include_router(system.router)
    app.include_router(mandates.router)
    if settings.web_dir.is_dir():
        # Mounted last so API routes win. Serves index.html (the dashboard / portal) and openapi.json.
        app.mount("/", StaticFiles(directory=settings.web_dir, html=True), name="web")
    else:
        log.warning("Web UI directory %s not found; run scripts/sync_web.sh", settings.web_dir)
    return app


app = create_app()  # uvicorn app.main:app
