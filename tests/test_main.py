from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_home_endpoint():
    response = client.get("/")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "running"
    assert data["project"] == "Autonomous AI Data Analyst"


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

def test_monthly_revenue_march():
    response = client.get("/analytics/monthly-revenue?month=3")

    assert response.status_code == 200

    data = response.json()

    assert data["month"] == 3
    assert data["total_revenue"] == 2805.0

def test_monthly_revenue_april():
    response = client.get("/analytics/monthly-revenue?month=4")

    assert response.status_code == 200
    assert response.json()["total_revenue"] == 0.0


def test_monthly_revenue_invalid_month():
    response = client.get("/analytics/monthly-revenue?month=13")

    assert response.status_code == 422