from fastapi.testclient import TestClient
from app.main import app
from app.core.config import settings

client = TestClient(app)

def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"

def test_draft_flow():
    spec = """
# Contexte
We must build an internal PMO tool.

# Fonctionnel
The system must generate a backlog and shall include acceptance criteria.
It must compute dependencies and critical path.

# Non-fonctionnel
Security must include audit logging and RBAC.
"""
    r = client.post(
        "/v1/projects/draft",
        headers={"X-API-Key": settings.api_key},
        json={"raw_text": spec},
    )
    assert r.status_code == 200
    data = r.json()
    assert "requirements" in data
    assert "backlog" in data
    assert "prioritized_backlog" in data
    assert "allocations" in data
