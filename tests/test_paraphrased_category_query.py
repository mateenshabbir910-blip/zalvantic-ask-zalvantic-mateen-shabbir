"""Regression tests for paraphrased category capability questions.

The question "How does Zalvantic use AI and automation?" names a service
category but is not a list question. Retrieval already returns both capability
lists for that category; these tests lock in the deterministic grounded
fallback that answers it instead of "I don't have that information".

Expected text is derived from the knowledge base, never hardcoded.
"""

import json
import re

from askz.api.pipeline import extract_citations
from askz.bm25_search import search_chunks
from askz.category_scope import (
    category_prefixes_from_anchor,
    is_category_enumeration_question,
    is_under_prefixes,
)
from askz.chunking import load_heading_chunks
from askz.generation import (
    NO_INFORMATION_RESPONSE,
    _best_matching_chunk,
    _build_complete_list_answer,
    _capability_list_scope,
    _chunk_items,
    _is_category_capability_question,
    _is_list_question,
    _is_section_capability_question,
    generate_answer,
)
from askz.retrieval import build_evidence_pack

PARAPHRASED_QUERY = "How does Zalvantic use AI and automation?"
EXACT_AI_QUERY = "How does Zalvantic use AI?"
CANONICAL_QUERY = "What services are included under AI & Automation?"
BUILD_QUERY = "What is included under Build & Engineering?"
SUMMARY_QUERY = "What are the main service categories?"
BROAD_QUERY = (
    "Describe all five Zalvantic service categories and explain the "
    "capabilities offered under each category."
)

# Deliberately ungrounded so generation must use the deterministic fallback.
UNGROUNDED_ANSWER = (
    "- Zalvantic uses quantum teleportation for same-day lunar delivery.\n"
    "- The company offers perpetual-motion storage to every client."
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


def pack_for(question):
    results = search_chunks(question, strategy="heading", top_k=5)

    return build_evidence_pack(results, question=question)


def best_and_scope(question, pack):
    best = _best_matching_chunk(question, pack)
    scope = [
        chunk
        for chunk in _capability_list_scope(question, best, pack)
        if chunk.get("is_capability_list")
    ]

    return best, scope


def list_items(scope):
    items = []

    for chunk in scope:
        items.extend(_chunk_items(chunk))

    return items


def answer_items(answer):
    return {
        re.sub(r"\s*\[\d+\]$", "", line.strip().lstrip("- ").strip())
        for line in answer.splitlines()
        if line.strip()
    }


def test_paraphrased_query_is_gated_as_a_category_capability_question():
    pack = pack_for(PARAPHRASED_QUERY)
    best, scope = best_and_scope(PARAPHRASED_QUERY, pack)

    assert _is_list_question(PARAPHRASED_QUERY) is False
    assert _is_category_capability_question(
        PARAPHRASED_QUERY,
        best,
        pack,
    )
    assert len(scope) >= 2
    assert {chunk["source"] for chunk in scope} == {best["source"]}


def test_paraphrased_query_retrieves_every_capability_list_in_the_category():
    pack = pack_for(PARAPHRASED_QUERY)
    _, scope = best_and_scope(PARAPHRASED_QUERY, pack)

    parents = {chunk["heading"].split(" > ")[-2] for chunk in scope}

    assert len(parents) >= 2
    assert all(chunk["items"] for chunk in scope)


def test_paraphrased_query_falls_back_to_grounded_capability_lists(monkeypatch):
    pack = pack_for(PARAPHRASED_QUERY)
    best, scope = best_and_scope(PARAPHRASED_QUERY, pack)
    install_fake_ollama(monkeypatch, UNGROUNDED_ANSWER)

    answer = generate_answer(
        PARAPHRASED_QUERY,
        pack,
        model="test-model",
        timeout=5,
    )

    assert answer != "I don't have that information"
    assert set(list_items(scope)) <= answer_items(answer)

    citations = extract_citations(answer, pack, PARAPHRASED_QUERY)
    scope_ids = {chunk.get("chunk_id") for chunk in scope}
    expected_refs = {
        index
        for index, chunk in enumerate(pack, start=1)
        if chunk.get("chunk_id") in scope_ids
    }

    assert {citation.source for citation in citations} == {best["source"]}
    assert {citation.ref for citation in citations} == expected_refs


def test_exact_ai_query_falls_back_to_grounded_ai_integration_evidence(
    monkeypatch,
):
    pack = pack_for(EXACT_AI_QUERY)
    best, _ = best_and_scope(EXACT_AI_QUERY, pack)

    assert best["heading"] == "AI & Automation > AI Integration"
    assert _is_section_capability_question(EXACT_AI_QUERY, best, pack)
    assert _build_complete_list_answer(
        EXACT_AI_QUERY,
        pack,
        best,
        False,
    )

    install_fake_ollama(monkeypatch, NO_INFORMATION_RESPONSE)

    answer = generate_answer(
        EXACT_AI_QUERY,
        pack,
        model="test-model",
        timeout=5,
    )

    assert answer != NO_INFORMATION_RESPONSE

    capability_list = next(
        chunk
        for chunk in pack
        if chunk.get("heading") == (
            "AI & Automation > AI Integration > Capabilities listed"
        )
    )

    assert best["text"].strip() in answer

    for item in _chunk_items(capability_list):
        assert item in answer

    citations = extract_citations(answer, pack, EXACT_AI_QUERY)
    expected_refs = {
        index
        for index, chunk in enumerate(pack, start=1)
        if chunk.get("chunk_id") in {
            best.get("chunk_id"),
            capability_list.get("chunk_id"),
        }
    }

    assert {citation.ref for citation in citations} == expected_refs
    assert {citation.source for citation in citations} == {
        "ai_automation.md"
    }


def test_mixed_topic_ai_question_does_not_trigger_section_fallback():
    query = "How does Zalvantic use AI in healthcare?"
    pack = pack_for(query)
    best, _ = best_and_scope(query, pack)

    assert _is_section_capability_question(query, best, pack) is False
    assert _build_complete_list_answer(query, pack, best, False) is None


def test_canonical_ai_query_still_returns_both_capability_lists(monkeypatch):
    pack = pack_for(CANONICAL_QUERY)
    best, scope = best_and_scope(CANONICAL_QUERY, pack)
    install_fake_ollama(monkeypatch, UNGROUNDED_ANSWER)

    answer = generate_answer(
        CANONICAL_QUERY,
        pack,
        model="test-model",
        timeout=5,
    )

    assert _is_list_question(CANONICAL_QUERY) is True
    assert len(scope) >= 2
    assert set(list_items(scope)) <= answer_items(answer)

    citations = extract_citations(answer, pack, CANONICAL_QUERY)

    assert {citation.source for citation in citations} == {best["source"]}


def test_build_and_engineering_stays_scoped_to_its_own_document():
    pack = pack_for(BUILD_QUERY)
    best, scope = best_and_scope(BUILD_QUERY, pack)

    assert scope
    assert {chunk["source"] for chunk in scope} == {best["source"]}

    answer = _build_complete_list_answer(BUILD_QUERY, pack, best, False)

    assert answer
    assert set(list_items(scope)) <= answer_items(answer)

    citations = extract_citations(answer, pack, BUILD_QUERY)

    assert {citation.source for citation in citations} == {best["source"]}


def test_summary_query_is_not_expanded_to_capabilities():
    pack = pack_for(SUMMARY_QUERY)
    best, scope = best_and_scope(SUMMARY_QUERY, pack)

    assert _is_category_capability_question(SUMMARY_QUERY, best, pack) is False
    assert scope == []

    answer = _build_complete_list_answer(SUMMARY_QUERY, pack, best, False)

    assert answer
    assert set(_chunk_items(best)) <= answer_items(answer)

    capability_items = {
        item
        for chunk in load_heading_chunks()
        if chunk.get("is_capability_list")
        for item in _chunk_items(chunk)
    }

    assert capability_items
    assert capability_items.isdisjoint(answer_items(answer))


def test_broad_enumeration_query_still_expands_every_category():
    assert is_category_enumeration_question(BROAD_QUERY) is True

    pack = pack_for(BROAD_QUERY)
    anchor = _best_matching_chunk(BROAD_QUERY, pack)
    _, scope = best_and_scope(BROAD_QUERY, pack)
    chunks = load_heading_chunks()
    prefixes = category_prefixes_from_anchor(anchor, chunks)
    expected_sources = {
        chunk["source"]
        for chunk in chunks
        if is_under_prefixes(chunk, prefixes)
    }

    assert prefixes
    assert expected_sources
    assert expected_sources <= {chunk["source"] for chunk in scope}


def test_unrelated_prose_questions_are_not_gated():
    questions = (
        "Tell me about FastAPI development.",
        "Tell me about Zalvantic.",
        "What are your office locations?",
    )

    for question in questions:
        pack = pack_for(question)
        best = _best_matching_chunk(question, pack)

        assert _is_category_capability_question(
            question,
            best,
            pack,
        ) is False
