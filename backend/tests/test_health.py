from fastapi.testclient import TestClient
from app.main import app


def test_health_returns_ok(): #name of your unit test case
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200 # actual test
    assert response.json() == {"status": "ok"} # expected result