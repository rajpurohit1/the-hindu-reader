import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)

def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_settings_defaults():
    response = client.get("/api/settings")
    assert response.status_code == 200
    assert "default_prompt" in response.json()

def test_dashboard_shape():
    response = client.get("/api/dashboard")
    assert response.status_code == 200
    body = response.json()
    assert "total_pages" in body
    assert "incomplete_newspapers" in body
