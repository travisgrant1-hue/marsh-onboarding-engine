"""Regenerate docs/openapi.json from the running FastAPI app (the code is the source of truth).

python scripts/export_openapi.py
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("AUTH_MODE", "dev")
os.environ.setdefault("APP_ENV", "dev")
os.environ["DATABASE_URL"] = f"sqlite:///{Path(tempfile.mkdtemp()) / 'openapi.db'}"

from app.main import create_app  # noqa: E402

spec = create_app().openapi()
spec["servers"] = [
    {
        "url": "https://{host}",
        "description": "Placeholder: the engine's Azure Container Apps host",
        "variables": {"host": {"default": "onboarding-api.example"}},
    }
]
spec.setdefault("components", {})["securitySchemes"] = {
    "entraId": {
        "type": "oauth2",
        "description": "Microsoft Entra ID bearer token. App roles / scopes: onboarding.read, onboarding.write, "
        "gates.approve, integrations.write, portal.read (partners: own mandates only).",
        "flows": {
            "clientCredentials": {
                "tokenUrl": "https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token",
                "scopes": {
                    s: s for s in ("onboarding.read", "onboarding.write", "gates.approve", "integrations.write", "portal.read")
                },
            }
        },
    }
}
spec["security"] = [{"entraId": []}]
out = ROOT / "docs" / "openapi.json"
out.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(f"Wrote {out} ({len(spec['paths'])} paths)")
