import pytest

from app import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def test_index_lists_endpoints(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "/health" in response.get_json()["endpoints"]


def test_health_returns_ok(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_info_contains_runtime_details(client):
    data = client.get("/info").get_json()
    expected_keys = {"version", "hostname", "python", "uptime_seconds", "environment"}
    assert expected_keys <= data.keys()
    assert data["uptime_seconds"] >= 0


def test_unknown_route_returns_404(client):
    assert client.get("/does-not-exist").status_code == 404
