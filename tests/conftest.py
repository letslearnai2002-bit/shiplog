import pytest
from fastapi.testclient import TestClient

from shiplog.app import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("SHIPLOG_DB", str(tmp_path / "test.db"))
    return TestClient(app)


@pytest.fixture
def project(client):
    client.post("/api/projects", json={"slug": "demo", "name": "Demo"})
    return "demo"
