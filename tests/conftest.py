from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from bridge.api.app import app
from bridge.service import service


@pytest.fixture(autouse=True)
def reset_service_state() -> None:
    service.reset_runtime_state()


@pytest.fixture()
def client() -> TestClient:
    return TestClient(app)
