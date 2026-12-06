from app.main import create_app


def client():
    return create_app().test_client()


def test_health_returns_ok():
    response = client().get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_info_has_expected_fields():
    data = client().get("/api/info").get_json()
    assert data["app"] == "status-api"
    assert {"version", "hostname", "python", "uptime_seconds"} <= data.keys()


def test_unknown_route_is_404():
    assert client().get("/nope").status_code == 404
