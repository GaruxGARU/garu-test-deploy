from app.config import Settings
from app.main import create_app


def auth(token):
    return {"Authorization": f"Bearer {token}"}


def test_health(client):
    assert client.get("/health/live").json()["status"] == "alive"
    assert client.get("/health/ready").json()["status"] == "ready"
    assert client.get("/api/config").json()["project"] == "SAFWA"


def test_authentication(client, dispatcher_token):
    assert client.post("/api/login", json={"username": "dispatcher", "password": "wrong"}).status_code == 401
    assert client.get("/api/work-orders").status_code == 401
    assert client.get("/api/me", headers=auth(dispatcher_token)).json()["role"] == "dispatcher"
    assert client.get("/api/me", headers=auth(dispatcher_token + "tampered")).status_code == 401


def test_workflow_and_audit(client, dispatcher_token, tech_token):
    created = client.post("/api/work-orders", headers=auth(dispatcher_token), json={"title": "Validate deployment status", "site": "Training Lab", "priority": "High", "assigned_to": 2})
    assert created.status_code == 201
    order_id = created.json()["id"]
    assert client.patch(f"/api/work-orders/{order_id}", headers=auth(tech_token), json={"status": "Resolved"}).status_code == 409
    updated = client.patch(f"/api/work-orders/{order_id}", headers=auth(tech_token), json={"status": "In Progress"})
    assert updated.status_code == 200
    assert client.patch(f"/api/work-orders/{order_id}", headers=auth(tech_token), json={"status": "Resolved"}).status_code == 200
    assert client.patch(f"/api/work-orders/{order_id}", headers=auth(tech_token), json={"status": "Open"}).status_code == 409
    assert len(client.get("/api/audit", headers=auth(dispatcher_token)).json()) >= 3


def test_role_boundaries(client, dispatcher_token, tech_token):
    assert client.post("/api/work-orders", headers=auth(tech_token), json={"title": "Unauthorized ticket", "site": "Site"}).status_code == 403
    assert client.get("/api/users", headers=auth(tech_token)).status_code == 403
    assert client.get("/api/metrics", headers=auth(tech_token)).status_code == 403
    assert client.patch("/api/work-orders/1", headers=auth(tech_token), json={"priority": "Low"}).status_code == 403
    assert client.get("/api/work-orders/4", headers=auth(tech_token)).status_code == 403
    assert client.post("/api/work-orders/4/incidents", headers=auth(tech_token), json={"severity": "High", "message": "Attempting another person's order"}).status_code == 403
    assert client.patch("/api/work-orders/1", headers=auth(dispatcher_token), json={"assigned_to": 99999}).status_code == 422


def test_incidents_metrics_filter(client, dispatcher_token, tech_token):
    incident = client.post("/api/work-orders/1/incidents", headers=auth(tech_token), json={"severity": "High", "message": "ALB target group shows unhealthy status."})
    assert incident.status_code == 201
    assert client.get("/api/metrics", headers=auth(dispatcher_token)).json()["incident_count"] == 2
    assert len(client.get("/api/work-orders?mine=true", headers=auth(tech_token)).json()) == 3
    assert len(client.get("/api/work-orders?status=Invalid", headers=auth(dispatcher_token)).json().get("detail", "")) > 0


def test_evidence_requires_bucket(client, dispatcher_token):
    r = client.post("/api/work-orders/1/evidence", headers=auth(dispatcher_token), files={"file": ("readme.txt", b"hello", "text/plain")})
    assert r.status_code == 503


def test_invalid_readiness_configuration():
    from pytest import raises
    with raises(ValueError):
        create_app(Settings(app_secret="short", app_env="production", database_url="sqlite:///wrong.db"))
    with raises(ValueError):
        create_app(Settings(app_secret="adequate-length-32-char-secret-key!", app_env="production", database_url="postgresql+psycopg://localhost/db", training_readiness_fail=True))


def test_training_readiness_fault_is_staging_only(client):
    from fastapi.testclient import TestClient
    db_url = client.app.state.settings.database_url
    app = create_app(Settings(database_url=db_url, app_secret="another-valid-training-test-secret-123", app_env="local", training_readiness_fail=True))
    with TestClient(app) as fault_client:
        assert fault_client.get("/health/live").status_code == 200
        assert fault_client.get("/health/ready").status_code == 503

def test_config_excludes_secret(client):
    config = client.get("/api/config").json()
    assert "app_secret" not in config
    assert "database_url" not in config
