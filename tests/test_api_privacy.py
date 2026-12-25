import sqlite3

import pytest

from askz.api.database import QuestionLogStore
from askz.api.privacy import (
    EMAIL_PLACEHOLDER,
    PHONE_PLACEHOLDER,
    SECRET_PLACEHOLDER,
    detect_language,
    sanitize_question,
)
from askz.api.pipeline import (
    STATUS_ANSWERED,
    STATUS_GENERATION_ERROR,
    STATUS_INJECTION_REFUSAL,
    STATUS_INSUFFICIENT_EVIDENCE,
    STATUS_POLICY_REFUSAL,
    classify_answer,
)
from askz.generation import NO_INFORMATION_RESPONSE
from askz.guardrails import POLICY_REFUSAL_RESPONSE, PROMPT_INJECTION_RESPONSE


def test_email_addresses_are_redacted():
    text = sanitize_question(
        "My email is student@example.com and backup@uni.edu.pk"
    )

    assert "student@example.com" not in text
    assert "backup@uni.edu.pk" not in text
    assert text.count(EMAIL_PLACEHOLDER) == 2
    assert "My email is" in text


@pytest.mark.parametrize(
    "phone",
    [
        "+92 300 1234567",
        "03001234567",
        "(555) 123-4567",
        "+1-202-555-0143",
    ],
)
def test_phone_like_numbers_are_redacted(phone):
    text = sanitize_question(f"Please call {phone} tomorrow")

    assert PHONE_PLACEHOLDER in text
    assert phone not in text


def test_long_numeric_identifiers_are_redacted():
    text = sanitize_question("Reference 1234567890 should not be stored")

    assert "1234567890" not in text
    assert PHONE_PLACEHOLDER in text


def test_common_secret_formats_are_redacted():
    text = sanitize_question(
        "Use sk-abcdefgh12345678 and Bearer abcdefghijklmnop123"
    )

    assert "sk-abcdefgh12345678" not in text
    assert "abcdefghijklmnop123" not in text
    assert text.count(SECRET_PLACEHOLDER) == 2


def test_control_characters_are_removed_and_spacing_is_normalised():
    text = sanitize_question("Hello\x00   world\n\tagain")

    assert "\x00" not in text
    assert text == "Hello world again"


def test_question_is_truncated_to_the_configured_limit():
    text = sanitize_question("a" * 100, max_chars=20)

    assert len(text) == 23
    assert text.endswith("...")


def test_sanitize_requires_a_string():
    with pytest.raises(TypeError):
        sanitize_question(None)


def test_language_detection_reuses_existing_markers():
    assert detect_language("What services does Zalvantic offer?") == "english"
    assert detect_language("Zalvantic ki khidmatein kya hain?") == "roman_urdu"


def test_answer_status_classification_covers_all_outcomes():
    assert classify_answer("Grounded answer [1].") == STATUS_ANSWERED
    assert classify_answer(POLICY_REFUSAL_RESPONSE) == STATUS_POLICY_REFUSAL
    assert (
        classify_answer(PROMPT_INJECTION_RESPONSE)
        == STATUS_INJECTION_REFUSAL
    )
    assert (
        classify_answer(NO_INFORMATION_RESPONSE)
        == STATUS_INSUFFICIENT_EVIDENCE
    )
    assert classify_answer("") == STATUS_GENERATION_ERROR


def test_logged_question_is_sanitised_and_has_no_raw_personal_data(client):
    settings = client.app.state.settings
    question = "Email a@b.com or call +92 300 1234567 about services"

    with client.stream(
        "POST",
        "/chat",
        json={"question": question},
    ) as response:
        "".join(response.iter_text())

    with sqlite3.connect(settings.database_path) as connection:
        row = connection.execute(
            "SELECT anonymised_question FROM question_logs"
        ).fetchone()

    stored = row[0]
    assert "a@b.com" not in stored
    assert "+92 300 1234567" not in stored
    assert EMAIL_PLACEHOLDER in stored
    assert PHONE_PLACEHOLDER in stored


def test_database_schema_stores_no_network_identifiers(client):
    settings = client.app.state.settings

    with sqlite3.connect(settings.database_path) as connection:
        columns = {
            row[1]
            for row in connection.execute(
                "PRAGMA table_info(question_logs)"
            ).fetchall()
        }

    assert columns == {
        "id",
        "anonymised_question",
        "created_at",
        "was_answered",
        "answer_status",
        "language",
    }
    assert not any(
        marker in column
        for column in columns
        for marker in ("ip", "address", "user", "email", "phone")
    )


def test_store_uses_parameterized_queries(tmp_path):
    store = QuestionLogStore(tmp_path / "analytics.sqlite")
    store.initialize()
    payload = "'); DROP TABLE question_logs;--"

    store.log_question(
        anonymised_question=payload,
        answer_status="answered",
        language="english",
    )

    assert store.count_all() == 1
    assert store.unanswered(10) == []
    assert store.ping() is True


def test_log_question_rejects_empty_or_non_string(tmp_path):
    store = QuestionLogStore(tmp_path / "analytics.sqlite")
    store.initialize()

    with pytest.raises(ValueError):
        store.log_question("", "answered", "english")

    with pytest.raises(ValueError):
        store.log_question(None, "answered", "english")


def test_retention_helper_requires_explicit_positive_days(tmp_path):
    store = QuestionLogStore(tmp_path / "analytics.sqlite")
    store.initialize()

    with pytest.raises(ValueError):
        store.purge_older_than(0)

    with pytest.raises(ValueError):
        store.purge_older_than(-1)

    assert store.purge_older_than(30) == 0
