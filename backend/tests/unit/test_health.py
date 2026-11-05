from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_returns_ok():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_carries_a_request_id():
    response = client.get("/api/v1/health")
    assert response.headers["X-Request-ID"]


def test_unknown_route_returns_404():
    assert client.get("/api/v1/inexistant").status_code == 404


def test_cors_allows_the_configured_frontend():
    response = client.options(
        "/api/v1/health",
        headers={"Origin": "http://localhost:5173", "Access-Control-Request-Method": "GET"},
    )
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"


def test_cors_rejects_an_unknown_origin():
    response = client.options(
        "/api/v1/health",
        headers={"Origin": "https://inconnu.example", "Access-Control-Request-Method": "GET"},
    )
    assert "access-control-allow-origin" not in response.headers


def test_ci_must_fail():
    """Volontairement cassé (US-002) : prouve que la CI échoue. Retiré au commit suivant."""
    assert False
