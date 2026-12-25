from fastapi.testclient import TestClient
from app.main import app

def test_health():
    with TestClient(app) as client:
        response = client.get("/api/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"

def test_dashboard_shape():
    with TestClient(app) as client:
        data = client.get("/api/dashboard/stats").json()
        assert "total_packets" in data
        assert "monitoring_active" in data
