import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from askz.api.config import Settings
from askz.api.database import QuestionLogStore
from askz.api.pipeline import RAGPipeline
from askz.api.routes import _require_admin_access


class FakeRequest:
    def __init__(self, host, headers=None):
        self.client = type("Client", (), {"host": host})()
        self.headers = headers or {}


def test_page_handles_an_empty_database(client):
    response = client.get("/admin/unanswered")

    assert response.status_code == 200
    assert "No unanswered questions have been logged." in response.text
    assert "Total unanswered: <strong>0</strong>" in response.text


def test_admin_root_serves_the_dashboard(client):
    response = client.get("/admin")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert "<title>Unanswered questions" in response.text
    assert "Total unanswered: <strong>0</strong>" in response.text


def test_admin_root_and_unanswered_alias_serve_the_same_page(client):
    root = client.get("/admin")
    alias = client.get("/admin/unanswered")

    assert root.status_code == 200
    assert alias.status_code == 200
    assert root.text == alias.text


def test_store_counts_and_orders_unanswered_rows(tmp_path):
    store = QuestionLogStore(tmp_path / "analytics.sqlite")
    store.initialize()
    store.log_question("answered", "answered", "english")
    store.log_question("first refusal", "policy_refusal", "english")
    store.log_question("second refusal", "insufficient_evidence", "roman_urdu")
    store.log_question("third failure", "generation_error", "english")

    rows = store.unanswered(10)

    assert store.count_all() == 4
    assert store.count_unanswered() == 3
    assert [row.anonymised_question for row in rows] == [
        "third failure",
        "second refusal",
        "first refusal",
    ]
    assert [row.id for row in rows] == sorted(
        [row.id for row in rows],
        reverse=True,
    )


def test_page_lists_unanswered_questions_with_escaped_markup(client):
    store = client.app.state.store
    store.log_question(
        "<script>alert('x')</script> payment question",
        "policy_refusal",
        "english",
    )
    store.log_question(
        "Roman Urdu sawal",
        "insufficient_evidence",
        "roman_urdu",
    )

    response = client.get("/admin/unanswered")

    assert response.status_code == 200
    assert "&lt;script&gt;alert(&#x27;x&#x27;)&lt;/script&gt;" in response.text
    assert "<script>alert" not in response.text
    assert "Roman Urdu sawal" in response.text
    assert "policy_refusal" in response.text
    assert "insufficient_evidence" in response.text
    assert "Total unanswered: <strong>2</strong>" in response.text


def test_page_reads_new_rows_without_restart(client):
    store = client.app.state.store

    assert "first question" not in client.get("/admin/unanswered").text

    store.log_question("first question", "policy_refusal", "english")

    assert "first question" in client.get("/admin/unanswered").text


def test_page_requires_local_client():
    settings = Settings()

    with pytest.raises(HTTPException) as error:
        _require_admin_access(FakeRequest("203.0.113.5"), settings)

    assert error.value.status_code == 403
    assert "local-only" in error.value.detail


def test_page_accepts_local_client(build_app):
    _require_admin_access(FakeRequest("127.0.0.1"), Settings())
    _require_admin_access(FakeRequest("::1"), Settings())
    _require_admin_access(FakeRequest("testclient"), Settings())


def test_admin_token_is_required_when_configured(build_app):
    app = build_app(admin_token="s3cret")

    with TestClient(app) as client:
        denied = client.get("/admin/unanswered")
        wrong = client.get(
            "/admin/unanswered",
            headers={"X-Admin-Token": "wrong"},
        )
        allowed = client.get(
            "/admin/unanswered",
            headers={"X-Admin-Token": "s3cret"},
        )

    assert denied.status_code == 403
    assert wrong.status_code == 403
    assert allowed.status_code == 200


def test_admin_root_requires_token_when_configured(build_app):
    app = build_app(admin_token="s3cret")

    with TestClient(app) as client:
        denied = client.get("/admin")
        allowed = client.get(
            "/admin",
            headers={"X-Admin-Token": "s3cret"},
        )

    assert denied.status_code == 403
    assert allowed.status_code == 200
    assert "Total unanswered" in allowed.text


def test_policy_refusals_appear_on_the_unanswered_page(build_app):
    pipeline = RAGPipeline(Settings())
    pipeline._ready = True
    pipeline._index = object()
    app = build_app(pipeline=pipeline)

    with TestClient(app) as client:
        with client.stream(
            "POST",
            "/chat",
            json={"question": "What is the exact price of a custom project?"},
        ) as response:
            "".join(response.iter_text())

        page = client.get("/admin/unanswered")

    assert page.status_code == 200
    assert "What is the exact price of a custom project?" in page.text
    assert "policy_refusal" in page.text
    assert "Total unanswered: <strong>1</strong>" in page.text
