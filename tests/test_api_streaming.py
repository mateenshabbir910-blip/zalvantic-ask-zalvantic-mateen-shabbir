import pytest

from askz.api.streaming import sse_event, split_answer_segments


def test_sse_event_has_correct_framing():
    frame = sse_event("token", {"text": "Zalvantic"})

    assert frame == 'event: token\ndata: {"text": "Zalvantic"}\n\n'


def test_sse_event_preserves_unicode_and_newlines():
    frame = sse_event("token", {"text": "خدمات\nline"})

    assert '"خدمات\\nline"' in frame
    assert frame.startswith("event: token\ndata: ")
    assert frame.endswith("\n\n")


def test_sse_event_rejects_empty_names():
    with pytest.raises(ValueError):
        sse_event("", {"text": "x"})


def test_split_answer_segments_round_trips_multiline_text():
    answer = (
        "Zalvantic offers:\n"
        "- AI integration\n"
        "- Business automation\n"
        "- Custom software"
    )
    segments = split_answer_segments(answer)

    assert "".join(segments) == answer
    assert segments[0] == "Zalvantic offers:\n"
    assert any(segment.startswith("- AI integration") for segment in segments)


def test_split_answer_segments_preserves_long_prose():
    answer = " ".join(f"Sentence number {index}." for index in range(60))
    segments = split_answer_segments(answer, max_chars=80)

    assert len(segments) > 1
    assert "".join(segments) == answer
    assert all(len(segment) <= 80 for segment in segments)


def test_split_answer_segments_handles_unbroken_text():
    answer = "x" * 500
    segments = split_answer_segments(answer, max_chars=100)

    assert "".join(segments) == answer
    assert all(len(segment) <= 100 for segment in segments)
    assert len(segments) == 5


def test_split_answer_segments_returns_empty_for_empty_answer():
    assert split_answer_segments("") == []
    assert split_answer_segments(None) == []


def test_split_answer_segments_rejects_bad_limit():
    with pytest.raises(ValueError):
        split_answer_segments("text", max_chars=0)


def test_stream_reports_stage_events_before_tokens(client, parse_events):
    with client.stream(
        "POST",
        "/chat",
        json={"question": "What services does Zalvantic offer?"},
    ) as response:
        body = "".join(response.iter_text())

    events = parse_events(body)
    statuses = [data["stage"] for name, data in events if name == "status"]

    assert statuses == ["retrieving", "streaming"]
    first_token_index = next(
        index
        for index, (name, _) in enumerate(events)
        if name == "token"
    )
    retrieving_index = next(
        index
        for index, (name, data) in enumerate(events)
        if name == "status" and data.get("stage") == "retrieving"
    )
    assert retrieving_index < first_token_index


def test_stream_headers_disable_caching(client):
    with client.stream(
        "POST",
        "/chat",
        json={"question": "What services does Zalvantic offer?"},
    ) as response:
        assert response.headers["cache-control"] == "no-cache"
        assert response.headers["x-accel-buffering"] == "no"
        "".join(response.iter_text())


def test_client_disconnect_mid_stream_does_not_break_service(client):
    with client.stream(
        "POST",
        "/chat",
        json={"question": "What services does Zalvantic offer?"},
    ) as response:
        iterator = response.iter_text()
        next(iterator)

    assert client.get("/health").status_code == 200
