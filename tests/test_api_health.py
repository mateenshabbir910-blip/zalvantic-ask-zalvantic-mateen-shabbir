from fastapi.testclient import TestClient


class BrokenStore:
    def initialize(self):
        return None

    def ping(self):
        raise RuntimeError("database unavailable")

    def log_question(self, **kwargs):
        raise RuntimeError("database unavailable")


class NotReadyPipeline:
    ready = False

    def ensure_ready(self):
        return None


def test_health_returns_200_when_components_are_ready(client):
    response = client.get("/health")

    assert response.status_code == 200
    payload = response.json()
    assert payload == {
        "status": "ok",
        "service": "ask-zalvantic",
        "version": "0.8.0",
        "database": "connected",
        "rag_pipeline": "ready",
        "model": "available",
    }


def test_health_returns_503_when_database_is_unavailable(build_app):
    app = build_app(store=BrokenStore())

    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 503
    assert response.json()["database"] == "unavailable"
    assert response.json()["status"] == "degraded"


def test_health_returns_503_when_pipeline_is_not_ready(build_app):
    app = build_app(pipeline=NotReadyPipeline())

    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 503
    assert response.json()["rag_pipeline"] == "unavailable"


def test_health_returns_503_when_model_is_unavailable(build_app):
    app = build_app(model_checker=False)

    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 503
    payload = response.json()
    assert payload["model"] == "unavailable"
    assert payload["database"] == "connected"


def test_health_response_does_not_expose_sensitive_configuration(client):
    response = client.get("/health")
    body = response.text.lower()

    assert set(response.json()) == {
        "status",
        "service",
        "version",
        "database",
        "rag_pipeline",
        "model",
    }
    for marker in ("token", "secret", "password", "api_key", "os.environ"):
        assert marker not in body


def test_health_is_not_rate_limited_by_chat_limit(build_app):
    app = build_app(rate_limit_enabled=True, chat_rate_limit="1/minute")

    with TestClient(app) as client:
        for _ in range(12):
            assert client.get("/health").status_code == 200
