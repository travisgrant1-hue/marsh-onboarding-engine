"""Run one MPOWER sync and exit — for a scheduled Azure Container Apps Job or cron.

    python -m app.mpower.sync_job [--dry-run]

Exit code 0 = ok, 1 = partial (some records failed), 2 = failed.
"""

from __future__ import annotations

import json
import logging
import sys

from ..config import get_settings
from ..db import init_db
from .mapping import Mapping
from .sync import run_sync


def main(argv: list[str]) -> int:
    settings = get_settings()
    logging.basicConfig(level=settings.log_level, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    init_db(settings.db_url)
    result = run_sync(
        settings, Mapping.load(settings.mpower_mapping_file), trigger="job", dry_run=True if "--dry-run" in argv else None
    )
    print(json.dumps({k: v for k, v in result.items() if k != "changes"}, indent=2, default=str))
    return {"ok": 0, "partial": 1}.get(result.get("status", ""), 2)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
