"""Regression tests for broad category-enumeration questions.

These tests use the real knowledge-base chunks and the deterministic
retrieval helpers. Ollama is replaced with fake responses so the suite stays
offline. Expectations are derived from the knowledge base rather than
hardcoded category or capability names.
"""

import json

from askz.api.pipeline import extract_citations
from askz.bm25_search import search_chunks
from askz.category_scope import (
    category_prefixes_from_anchor,
    is_category_enumeration_question,
    is_under_prefixes,
)
from askz.chunking import load_heading_chunks
from askz.generation import (
    _allowed_specific_numbers,
    _best_matching_chunk,
    _capability_list_scope,
    generate_answer,
)
from askz.retrieval import build_evidence_pack

BROAD_QUERY = (
    "Describe all five Zalvantic service categories and explain the "
    "capabilities offered under each category."
)

SUMMARY_QUERY = "What are the main service categories?"
Q1_QUERY = "What services does Zalvantic offer?"


class FakeResponse:
    def __init__(self, answer):
        self.answer = answer

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def read(self):
        return json.dumps({"response": self.answer}).encode("utf-8")


def install_fake_ollama(monkeypatch, response):
    def fake_urlopen(request, timeout):
        return FakeResponse(response)

    monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)


def pack_for(question, **kwargs):
    results = search_chunks(question, strategy="heading", top_k=5)

    return build_evidence_pack(results, question=question, **kwargs)


def anchor_and_prefixes(pack):
    anchor = _best_matching_chunk(BROAD_QUERY, pack)
    prefixes = category_prefixes_from_anchor(anchor, load_heading_chunks())

    return anchor, prefixes


def service_sources(prefixes):
    return {
        chunk["source"]
        for chunk in load_heading_chunks()
        if is_under_prefixes(chunk, prefixes)
    }


def category_capability_ids(prefixes):
    return {
        chunk["chunk_id"]
        for chunk in load_heading_chunks()
        if chunk.get("is_capability_list")
        and is_under_prefixes(chunk, prefixes)
    }


def category_first_answer(pack):
    """Build a grounded answer that cites the anchor and every list."""
    lines = [f"- {item} [1]" for item in pack[0]["items"]]

    for index, chunk in enumerate(pack, start=1):
        if not chunk.get("is_capability_list"):
            continue

        for item in chunk["items"]:
            lines.append(f"- {item} [{index}]")

    return "\n".join(lines)


def test_broad_query_retrieves_every_category_capability_list():
    chunks = load_heading_chunks()
    pack = pack_for(BROAD_QUERY)
    anchor, prefixes = anchor_and_prefixes(pack)

    assert len(prefixes) >= 2
    assert anchor["chunk_id"] in {chunk["chunk_id"] for chunk in pack}

    expected_ids = category_capability_ids(prefixes)
    actual_ids = {
        chunk["chunk_id"]
        for chunk in pack
        if chunk.get("is_capability_list")
    }

    assert expected_ids
    assert actual_ids == expected_ids

    for prefix in prefixes:
        assert any(
            chunk.get("is_capability_list")
            and is_under_prefixes(chunk, [prefix])
            for chunk in chunks
        ), prefix

    assert service_sources(prefixes) <= {
        chunk["source"] for chunk in pack
    }
    assert sum(len(chunk["text"].strip()) for chunk in pack) <= 6000


def test_broad_query_scope_and_filter_cover_every_category():
    pack = pack_for(BROAD_QUERY)
    anchor, prefixes = anchor_and_prefixes(pack)

    scope = _capability_list_scope(BROAD_QUERY, anchor, pack)

    assert {chunk["chunk_id"] for chunk in scope} == category_capability_ids(
        prefixes
    )

    allowed = _allowed_specific_numbers(anchor, pack, BROAD_QUERY)

    assert allowed == set(range(1, len(pack) + 1))


def test_broad_query_answer_keeps_citations_from_all_categories(monkeypatch):
    pack = pack_for(BROAD_QUERY)
    install_fake_ollama(monkeypatch, category_first_answer(pack))

    answer = generate_answer(
        BROAD_QUERY,
        pack,
        model="test-model",
        timeout=5,
    )
    citations = extract_citations(answer, pack, BROAD_QUERY)
    _, prefixes = anchor_and_prefixes(pack)

    assert answer.strip()
    assert service_sources(prefixes) <= {
        citation.source for citation in citations
    }


def test_broad_query_fallback_is_category_first(monkeypatch):
    pack = pack_for(BROAD_QUERY)
    install_fake_ollama(monkeypatch, "Bananas are yellow.")

    answer = generate_answer(
        BROAD_QUERY,
        pack,
        model="test-model",
        timeout=5,
    )
    lines = answer.splitlines()
    anchor_items = pack[0]["items"]

    assert lines[: len(anchor_items)] == [
        f"- {item} [1]"
        for item in anchor_items
    ]

    citations = extract_citations(answer, pack, BROAD_QUERY)
    _, prefixes = anchor_and_prefixes(pack)

    assert service_sources(prefixes) <= {
        citation.source for citation in citations
    }


def test_single_category_queries_stay_scoped():
    chunks = load_heading_chunks()

    for question in (
        "What is included under Build & Engineering?",
        "What services are included under AI & Automation?",
    ):
        assert not is_category_enumeration_question(question)

        pack = pack_for(question)
        lists = [
            chunk for chunk in pack
            if chunk.get("is_capability_list")
        ]

        assert lists, question
        assert len({chunk["source"] for chunk in lists}) == 1, question

        source = lists[0]["source"]
        expected_ids = {
            chunk["chunk_id"]
            for chunk in chunks
            if chunk.get("is_capability_list")
            and chunk["source"] == source
        }

        assert {chunk["chunk_id"] for chunk in lists} == expected_ids


def test_every_named_category_question_stays_scoped():
    chunks = load_heading_chunks()
    titles = sorted({
        chunk["heading_path"][0]
        for chunk in chunks
        if chunk["source"] != "company_overview.md"
    })

    assert titles

    for title in titles:
        question = f"What services are included under {title}?"
        pack = pack_for(question)
        lists = [
            chunk for chunk in pack
            if chunk.get("is_capability_list")
        ]

        assert lists, question
        assert {chunk["source"] for chunk in lists} == {
            chunk["source"]
            for chunk in chunks
            if chunk.get("is_capability_list")
            and chunk["heading_path"][0] == title
        }, question


def test_summary_only_questions_do_not_expand():
    for question in (SUMMARY_QUERY, Q1_QUERY):
        assert not is_category_enumeration_question(question)

        pack = pack_for(question)

        assert pack
        assert not [
            chunk for chunk in pack
            if chunk.get("is_capability_list")
        ], question


def test_enumeration_gate_requires_all_three_signals():
    assert is_category_enumeration_question(BROAD_QUERY)
    assert is_category_enumeration_question(
        "Describe all service categories and their capabilities."
    )

    assert not is_category_enumeration_question(
        "What are the main service categories?"
    )
    assert not is_category_enumeration_question(
        "What services does Zalvantic offer?"
    )
    assert not is_category_enumeration_question(
        "Explain the capabilities under Build & Engineering."
    )


def test_enumeration_pack_respects_character_budget():
    full_pack = pack_for(BROAD_QUERY)
    limited_pack = pack_for(BROAD_QUERY, max_chars=1000)

    assert sum(
        len(chunk["text"].strip()) for chunk in limited_pack
    ) <= 1000
    assert len(limited_pack) < len(full_pack)


def test_explicit_chunk_budget_is_respected():
    limited_pack = pack_for(BROAD_QUERY, max_chunks=8)

    assert len(limited_pack) <= 8
