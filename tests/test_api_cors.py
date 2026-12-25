from fastapi.testclient import TestClient


def test_allowed_origin_receives_cors_header(client):
    response = client.get(
        "/health",
        headers={"Origin": "http://example.test"},
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://example.test"
    assert "access-control-allow-credentials" not in response.headers


def test_disallowed_origin_receives_no_cors_header(client):
    response = client.get(
        "/health",
        headers={"Origin": "https://attacker.example"},
    )

    assert "access-control-allow-origin" not in response.headers


def test_preflight_allows_documented_methods_and_headers(client):
    response = client.options(
        "/chat",
        headers={
            "Origin": "http://example.test",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type,x-admin-token",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://example.test"
    assert "POST" in response.headers["access-control-allow-methods"]
    allowed_headers = response.headers["access-control-allow-headers"].lower()
    assert "content-type" in allowed_headers
    assert "x-admin-token" in allowed_headers


def test_private_network_preflight_is_allowed_for_demo_origins(client):
    response = client.options(
        "/chat",
        headers={
            "Origin": "http://example.test",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
            "Access-Control-Request-Private-Network": "true",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-private-network"] == "true"
    assert response.headers["access-control-allow-origin"] == "http://example.test"


def test_private_network_preflight_can_be_disabled(build_app):
    app = build_app(cors_allow_private_network=False)

    with TestClient(app) as client:
        response = client.options(
            "/chat",
            headers={
                "Origin": "http://example.test",
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Private-Network": "true",
            },
        )

    assert response.status_code == 400


def test_wildcard_configuration_never_enables_credentials(build_app):
    app = build_app(cors_origins=("*",))

    with TestClient(app) as client:
        response = client.get(
            "/health",
            headers={"Origin": "https://any.example"},
        )

    assert response.headers["access-control-allow-origin"] == "*"
    assert "access-control-allow-credentials" not in response.headers
