import os
os.environ.setdefault("APP_SECRET", "test-bootstrap-secret-adequate-length-123")
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from app.bootstrap import initialize
from app.config import Settings
from app.main import create_app


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DEMO_DISPATCHER_PASSWORD", "dispatcher-test-password-2026")
    monkeypatch.setenv("DEMO_TECH_PASSWORD", "technician-test-password-2026")
    db_url = f"sqlite:///{tmp_path / 'training.db'}"
    engine = create_engine(db_url)
    initialize(engine, demo=True)
    app = create_app(Settings(database_url=db_url, app_secret="test-hmac-secret-long-enough-for-tests", app_env="local"))
    with TestClient(app) as client:
        yield client


@pytest.fixture()
def dispatcher_token(client):
    r = client.post("/api/login", json={"username": "dispatcher", "password": "dispatcher-test-password-2026"})
    assert r.status_code == 200
    return r.json()["access_token"]


@pytest.fixture()
def tech_token(client):
    r = client.post("/api/login", json={"username": "tech.amin", "password": "technician-test-password-2026"})
    assert r.status_code == 200
    return r.json()["access_token"]
