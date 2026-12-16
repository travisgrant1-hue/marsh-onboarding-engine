"""Optional in-process periodic sync (SYNC_INTERVAL_MINUTES > 0).

A plain asyncio task: sleep, run the sync in a worker thread, repeat. Errors are logged and the
loop carries on. Overlapping runs are prevented by run_sync's "already running" guard.

In Azure Container Apps, either keep this in-process scheduler with the app fixed at ONE replica,
or (recommended when scaling out) set SYNC_INTERVAL_MINUTES=0 on the API and run the same sync on a
schedule as a Container Apps Job: `python -m app.mpower.sync_job` (see infra/azure/main.bicep).
"""

from __future__ import annotations

import asyncio
import logging

from ..config import Settings
from .mapping import Mapping
from .sync import mpower_available, run_sync

log = logging.getLogger("engine.mpower.scheduler")


async def sync_loop(settings: Settings, mapping: Mapping) -> None:
    interval = settings.sync_interval_minutes * 60
    log.info("Background MPOWER sync every %d minutes", settings.sync_interval_minutes)
    while True:
        await asyncio.sleep(interval)
        if not mpower_available(settings):
            log.warning("Background sync skipped: MPOWER not configured")
            continue
        try:
            await asyncio.to_thread(run_sync, settings, mapping, trigger="scheduled")
        except Exception:  # noqa: BLE001
            log.exception("Background sync crashed; will try again next interval")


def start(settings: Settings, mapping: Mapping) -> asyncio.Task | None:
    if settings.sync_interval_minutes <= 0:
        return None
    return asyncio.create_task(sync_loop(settings, mapping), name="mpower-sync")
