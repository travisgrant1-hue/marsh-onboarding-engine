"""Application settings.

Every setting comes from an environment variable (or a local `.env` file in
development). In Azure, secrets are injected as Container Apps secrets that
reference Azure Key Vault, so no secret is ever written in code or config files.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Annotated, Literal

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # --- General -------------------------------------------------------------
    app_env: Literal["dev", "test", "prod"] = "dev"
    app_timezone: str = "Australia/Brisbane"  # "today" for plan / status calculations
    log_level: str = "INFO"
    public_base_url: str = "http://localhost:8000"  # used for the onboarding URL written back to MPOWER
    web_dir: Path = BASE_DIR / "web"
    poll_seconds: int = 15  # how often the web UI re-reads /v1/mandates in API mode

    # --- Storage -------------------------------------------------------------
    # SQLite by default; set DATABASE_URL for PostgreSQL / Azure Database for PostgreSQL,
    # e.g. postgresql+psycopg://user:pass@host:5432/onboarding?sslmode=require
    database_url: str | None = None
    sqlite_path: Path = BASE_DIR / "data" / "onboarding.db"

    # --- Inbound authentication (Microsoft Entra ID) -------------------------
    auth_mode: Literal["entra", "dev"] = "entra"
    entra_tenant_id: str | None = None
    entra_audience: str | None = None  # e.g. api://onboarding-engine or the app's client id
    entra_partner_claim: str = "extn.partnerName"  # claim holding a partner's organisation name
    cors_origins: Annotated[list[str], NoDecode] = Field(default_factory=list)  # comma-separated

    # --- MPOWER (Dynamics 365 / Dataverse) -----------------------------------
    mock_mpower: bool = False
    mpower_org_url: str | None = None  # e.g. https://{org}.crm6.dynamics.com (crm6 = Australia)
    mpower_tenant_id: str | None = None
    mpower_client_id: str | None = None
    mpower_client_secret: SecretStr | None = None
    mpower_cert_path: Path | None = None  # PEM private key + certificate, alternative to a secret
    mpower_cert_thumbprint: str | None = None
    mpower_mapping_file: Path = BASE_DIR / "app" / "mpower" / "mapping.yaml"
    mpower_timeout_seconds: float = 30.0
    mpower_max_retries: int = 5
    mpower_writeback: bool = False  # push engine-owned onboarding fields back to MPOWER
    mpower_dry_run: bool = False  # compute changes but write nothing (engine DB or MPOWER)
    sync_interval_minutes: int = 0  # 0 = no background sync (dev default); 15 in the prod example

    @field_validator("cors_origins", mode="before")
    @classmethod
    def _split_origins(cls, v):
        if isinstance(v, str):
            v = v.strip()
            if v.startswith("["):
                import json

                return json.loads(v)
            return [o.strip() for o in v.split(",") if o.strip()]
        return v

    @property
    def db_url(self) -> str:
        if self.database_url:
            return self.database_url
        self.sqlite_path.parent.mkdir(parents=True, exist_ok=True)
        return f"sqlite:///{self.sqlite_path}"

    @property
    def mpower_configured(self) -> bool:
        has_cred = bool(self.mpower_client_secret) or bool(self.mpower_cert_path)
        return bool(self.mpower_org_url and self.mpower_tenant_id and self.mpower_client_id and has_cred)


@lru_cache
def get_settings() -> Settings:
    return Settings()
