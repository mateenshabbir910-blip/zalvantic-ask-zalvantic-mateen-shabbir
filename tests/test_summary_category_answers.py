"""Regression tests for category-level questions answered by a summary.

A question such as "Which Python frameworks does Zalvantic work with?" names
the document category but no single child section. The document's Overview
lists the frameworks, so it must win over an arbitrary child section and must
not be expanded into every capability list.
"""

import json

from askz.chunking import load_heading_chunks
from askz.generation import (
    _best_matching_chunk,
    _build_complete_list_answer,
    _capability_list_scope,
    generate_answer,
    order_context_for_question,
    validate_generated_answer,
    validate_roman_urdu_answer,
)


class FakeResponse:
    def __init__(self, answer):
        self.answer = answer

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def read(self):
        return json.dumps({"response": self.answer}).encode("utf-8")


def install_fake_ollama(monkeypatch, answer):
    def fake_urlopen(request, timeout):
        return FakeResponse(answer)

    monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)


def chunks_for(source):
    return [
        chunk
        for chunk in load_heading_chunks()
        if chunk.get("source") == source
    ]


def overview_of(chunks, source):
    for chunk in chunks:
        path = chunk.get("heading", "").split(" > ")

        if chunk.get("source") == source and path[-1] == "Overview":
            return chunk

    raise AssertionError(f"Missing Overview for {source}")


BUILD_QUERY = "What does Zalvantic's Build & Engineering service cover?"
PYTHON_QUERY = "Which Python frameworks does Zalvantic work with?"
PYTHON_URDU_QUERY = "Zalvantic kon kon se Python frameworks use karta hai?"


def test_build_and_engineering_summary_question_uses_overview():
    pack = chunks_for("custom_software.md")
    overview = overview_of(pack, "custom_software.md")

    best = _best_matching_chunk(BUILD_QUERY, pack)
    scope = _capability_list_scope(BUILD_QUERY, best, pack)

    assert best is overview
    assert scope == [overview]


def test_build_and_engineering_summary_answer_contains_overview_facts():
    pack = chunks_for("custom_software.md")
    best = _best_matching_chunk(BUILD_QUERY, pack)

    answer = _build_complete_list_answer(BUILD_QUERY, pack, best, False)

    assert answer
    assert validate_generated_answer(answer, pack)
    for fact in ("custom software", "web applications", "SaaS platforms", "APIs"):
        assert fact.lower() in answer.lower()


def test_python_framework_question_uses_python_overview():
    pack = chunks_for("python_backend.md")
    overview = overview_of(pack, "python_backend.md")

    best = _best_matching_chunk(PYTHON_QUERY, pack)
    scope = _capability_list_scope(PYTHON_QUERY, best, pack)

    assert best is overview
    assert scope == [overview]


def test_python_framework_answer_names_every_framework():
    pack = chunks_for("python_backend.md")
    best = _best_matching_chunk(PYTHON_QUERY, pack)

    answer = _build_complete_list_answer(PYTHON_QUERY, pack, best, False)

    assert answer
    assert validate_generated_answer(answer, pack)
    for framework in ("FastAPI", "Django", "Flask"):
        assert framework in answer


def test_summary_is_ordered_before_child_sections():
    pack = chunks_for("python_backend.md")
    overview = overview_of(pack, "python_backend.md")

    ordered = order_context_for_question(PYTHON_QUERY, pack)

    assert ordered[0] is overview


def test_roman_urdu_framework_question_falls_back_to_grounded_answer(monkeypatch):
    pack = chunks_for("python_backend.md")
    install_fake_ollama(
        monkeypatch,
        "- Zalvantic quantum teleportation use karta hai.",
    )

    answer = generate_answer(
        PYTHON_URDU_QUERY,
        pack,
        model="test-model",
        timeout=5,
    )

    assert validate_roman_urdu_answer(answer, pack)
    for framework in ("FastAPI", "Django", "Flask"):
        assert framework in answer


def test_included_under_category_still_expands_to_capability_lists():
    question = "What services are included under Build & Engineering?"
    pack = chunks_for("custom_software.md")

    best = _best_matching_chunk(question, pack)
    scope = _capability_list_scope(question, best, pack)

    assert len(scope) > 1
    assert all(chunk.get("is_capability_list") for chunk in scope)
