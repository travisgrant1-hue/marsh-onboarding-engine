"""Shared fixtures. Every test gets its own SQLite file and a fixed 'today' (16 December 2026)."""

from __future__ import annotations

import copy
import json
import os
from datetime import date
from pathlib import Path

import httpx
import pytest

# Safe defaults before the app module is imported anywhere.
os.environ.setdefault("AUTH_MODE", "dev")
os.environ.setdefault("APP_ENV", "test")
os.environ.setdefault("MOCK_MPOWER", "true")
os.environ.setdefault("SYNC_INTERVAL_MINUTES", "0")
os.environ.setdefault("DATABASE_URL", "sqlite://")  # module-level app in app.main: in memory, unused by tests

from fastapi.testclient import TestClient  # noqa: E402

from app.config import Settings  # noqa: E402
from app.deps import get_today  # noqa: E402
from app.main import create_app  # noqa: E402
from app.mpower.client import DataverseClient  # noqa: E402
from app.mpower.mapping import Mapping  # noqa: E402
from app.mpower.mock import ORG_URL, MockDataverse, reset_shared_mock  # noqa: E402

TODAY = date(2026, 12, 16)
FIXTURES = Path(__file__).parent / "fixtures"
ROOT = Path(__file__).parent.parent


@pytest.fixture
def seed() -> list[dict]:
    """The beta's four sample mandates (SEED in web/index.html)."""
    return copy.deepcopy(json.loads((FIXTURES / "beta_seed.json").read_text(encoding="utf-8")))


@pytest.fixture
def settings_factory(tmp_path):
    def make(**kw) -> Settings:
        base = dict(
            _env_file=None,
            app_env="test",
            auth_mode="dev",
            mock_mpower=True,
            sync_interval_minutes=0,
            database_url=f"sqlite:///{tmp_path / 'test.db'}",
            public_base_url="https://onboarding.example",
        )
        base.update(kw)
        return Settings(**base)

    return make


@pytest.fixture
def make_client(settings_factory):
    def make(**kw) -> TestClient:
        reset_shared_mock()
        app = create_app(settings_factory(**kw))
        app.dependency_overrides[get_today] = lambda: TODAY
        return TestClient(app)

    yield make
    reset_shared_mock()


@pytest.fixture
def client(make_client) -> TestClient:
    return make_client()


@pytest.fixture
def mapping() -> Mapping:
    return Mapping.load()


@pytest.fixture
def mock_dv() -> MockDataverse:
    return MockDataverse()


@pytest.fixture
def dv_client(mock_dv):
    sleeps: list[float] = []
    c = DataverseClient(ORG_URL, lambda: "test-token", transport=httpx.MockTransport(mock_dv), sleep=sleeps.append)
    c.sleeps = sleeps  # type: ignore[attr-defined]
    yield c
    c.close()


def put_seed(client: TestClient, seed: list[dict]) -> None:
    for m in seed:
        body = {k: v for k, v in m.items() if k != "id"}
        r = client.put(f"/v1/mandates/{m['id']}", json=body)
        assert r.status_code == 200, r.text
