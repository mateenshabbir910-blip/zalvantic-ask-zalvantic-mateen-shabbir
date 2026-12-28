from fastapi.testclient import TestClient


def test_chat_returns_429_after_limit(build_app):
    app = build_app(rate_limit_enabled=True, chat_rate_limit="2/minute")

    with TestClient(app) as client:
        first = client.post(
            "/chat",
            json={"question": "What services does Zalvantic offer?"},
        )
        second = client.post(
            "/chat",
            json={"question": "What services does Zalvantic offer?"},
        )
        third = client.post(
            "/chat",
            json={"question": "What services does Zalvantic offer?"},
        )
        health = client.get("/health")

    assert first.status_code == 200
    assert second.status_code == 200
    assert third.status_code == 429
    payload = third.json()
    assert "rate limit exceeded" in payload["detail"].lower()
    assert payload["limit"] == "2 per 1 minute"
    assert third.headers["retry-after"] == "60"
    assert health.status_code == 200


def test_disabled_rate_limit_allows_repeated_requests(build_app):
    app = build_app(rate_limit_enabled=False, chat_rate_limit="1/minute")

    with TestClient(app) as client:
        statuses = [
            client.post(
                "/chat",
                json={"question": "What services does Zalvantic offer?"},
            ).status_code
            for _ in range(4)
        ]

    assert statuses == [200, 200, 200, 200]
