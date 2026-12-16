"""Shared FastAPI dependencies."""

from __future__ import annotations

from datetime import date

from fastapi import Depends, Request

from .config import Settings, get_settings
from .domain.planning import today_in
from .mpower.mapping import Mapping


def get_today(settings: Settings = Depends(get_settings)) -> date:
    """'Today' in Marsh's time zone (APP_TIMEZONE). Overridden in tests for deterministic dates."""
    return today_in(settings.app_timezone)


def get_mapping(request: Request) -> Mapping:
    return request.app.state.mapping
