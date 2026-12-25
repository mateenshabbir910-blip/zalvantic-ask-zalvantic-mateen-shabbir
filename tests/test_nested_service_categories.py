"""Regression tests for nested service-category retrieval and answers.

These tests use the real knowledge-base chunks and the deterministic retrieval
helpers. Ollama is replaced with fake responses so the suite stays offline.
"""

import json

from askz.bm25_search import search_chunks
from askz.chunking import load_heading_chunks
from askz.generation import (
    _capability_list_scope,
    _named_list_items,
    _best_matching_chunk,
    generate_answer,
    order_context_for_question,
    validate_generated_answer,
)
from askz.retrieval import build_evidence_pack


class FakeResponse:
    def __init__(self, answer):
        self.answer = answer

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def read(self):
        return json.dumps({"response": self.answer}).encode("utf-8")


def install_fake_ollama(monkeypatch, responses):
    call_count = {"value": 0}

    def fake_urlopen(request, timeout):
        call_count["value"] += 1
        return FakeResponse(responses.pop(0))

    monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)
    return call_count


def chunk_by_heading(suffix):
    for chunk in load_heading_chunks():
        if chunk["heading"].endswith(suffix):
            return chunk

    raise AssertionError(f"Missing chunk: {suffix}")


def ai_automation_results():
    return [
        chunk_by_heading("AI & Automation > Overview"),
        chunk_by_heading("Business Automation > Capabilities listed"),
        chunk_by_heading("AI Integration > Capabilities listed"),
        chunk_by_heading("AI & Automation > AI Integration"),
        chunk_by_heading("AI & Automation > Business Automation"),
    ]


def workflow_results():
    return [
        chunk_by_heading("Business Automation > Capabilities listed"),
        chunk_by_heading("AI & Automation > Overview"),
        chunk_by_heading("AI & Automation > Business Automation"),
        chunk_by_heading("Main Service Categories"),
        chunk_by_heading("AI & Automation > AI Integration"),
    ]


def workflow_examples_results():
    return [
        chunk_by_heading("AI & Automation > Overview"),
        chunk_by_heading("AI & Automation > Business Automation"),
        chunk_by_heading("Business Automation > Capabilities listed"),
        chunk_by_heading("AI & Automation > AI Integration"),
        chunk_by_heading("Digital Solutions"),
        chunk_by_heading("Digital Solutions > Capabilities listed"),
        chunk_by_heading("Main Service Categories"),
    ]


def build_engineering_results():
    return search_chunks(
        "What services are included under Build & Engineering?",
        strategy="heading",
        top_k=5,
    )


def build_engineering_items():
    return [
        item
        for chunk in load_heading_chunks()
        if chunk["source"] == "custom_software.md"
        and chunk.get("is_capability_list")
        for item in chunk["items"]
    ]


def business_automation_items():
    return chunk_by_heading("Business Automation > Capabilities listed")["items"]


def ai_integration_items():
    return chunk_by_heading("AI Integration > Capabilities listed")["items"]


def test_nested_workflow_item_exists_only_as_a_business_automation_bullet():
    chunks = load_heading_chunks()

    assert not any(
        "workflow automation" in chunk["heading"].lower()
        for chunk in chunks
    )

    business_items = business_automation_items()

    assert "Workflow automation and orchestration" in business_items
    # The knowledge base does not define child services or examples for it.
    assert not any(
        chunk.get("parent_id") == chunk_by_heading(
            "Business Automation > Capabilities listed"
        )["chunk_id"]
        for chunk in chunks
    )


def test_workflow_queries_rank_the_business_automation_list_first_in_bm25():
    for question in (
        "What services are included under Workflow automation and orchestration?",
        "Explain workflow automation and orchestration services offered by "
        "Zalvantic. Include the specific solutions and examples.",
    ):
        results = search_chunks(question, strategy="heading", top_k=5)

        assert results, question
        assert results[0]["heading"].endswith(
            "Business Automation > Capabilities listed"
        ), question
        assert "Workflow automation and orchestration" in results[0]["text"]


def test_ai_and_automation_question_retrieves_both_child_lists_in_bm25():
    results = search_chunks(
        "What services are included under AI & Automation?",
        strategy="heading",
        top_k=10,
    )
    headings = {result["heading"] for result in results}

    assert "AI & Automation > AI Integration > Capabilities listed" in headings
    assert "AI & Automation > Business Automation > Capabilities listed" in headings


def test_category_questions_expand_every_capability_list_under_that_category():
    cases = [
        ("What services are included under Build & Engineering?",
         "custom_software.md", 5),
        ("What services are included under AI & Automation?",
         "ai_automation.md", 2),
        ("What services are included under Python Backend?",
         "python_backend.md", 3),
        ("What services are included under Design & Brand?",
         "design_brand.md", 2),
        ("What services are included under Strategy & Consulting?",
         "strategy_consulting.md", 2),
    ]

    for question, source, expected_count in cases:
        results = search_chunks(question, strategy="heading", top_k=5)
        pack = build_evidence_pack(results, question=question)
        category_lists = [
            chunk
            for chunk in pack
            if chunk.get("is_capability_list")
            and chunk.get("source") == source
        ]

        assert len(category_lists) == expected_count, question
        assert len({chunk["chunk_id"] for chunk in category_lists}) == (
            expected_count
        ), question


def test_build_engineering_scope_covers_all_document_capability_lists():
    question = "What services are included under Build & Engineering?"
    pack = build_evidence_pack(
        build_engineering_results(),
        question=question,
    )
    ordered = order_context_for_question(question, pack)
    best = _best_matching_chunk(question, ordered)
    scope = _capability_list_scope(question, best, pack)

    assert best.get("is_capability_list")
    assert {chunk["heading"] for chunk in scope} == {
        chunk["heading"]
        for chunk in load_heading_chunks()
        if chunk["source"] == "custom_software.md"
        and chunk.get("is_capability_list")
    }


def test_specific_build_subsection_stays_scoped_to_its_own_list():
    question = "What services are included under SaaS Development?"
    pack = build_evidence_pack(
        search_chunks(question, strategy="heading", top_k=5),
        question=question,
    )
    ordered = order_context_for_question(question, pack)
    best = _best_matching_chunk(question, ordered)
    scope = _capability_list_scope(question, best, pack)

    assert [chunk["heading"] for chunk in scope] == [
        "Build & Engineering — Custom Software and Web Development > "
        "SaaS Development > Capabilities listed"
    ]


def test_build_engineering_answer_never_returns_parent_categories(monkeypatch):
    question = "What services are included under Build & Engineering?"
    pack = build_evidence_pack(
        build_engineering_results(),
        question=question,
    )
    parent_categories = [
        "Build & Engineering",
        "AI & Automation",
        "Python Backend",
        "Design & Brand",
        "Strategy & Consulting",
    ]
    wrong = "\n".join(
        f"- {category} [1]"
        for category in parent_categories
    )
    call_count = install_fake_ollama(monkeypatch, [wrong, wrong])

    result = generate_answer(question, pack)

    assert call_count["value"] == 2
    for category in parent_categories:
        assert category not in result
    for item in build_engineering_items():
        assert item in result
    assert validate_generated_answer(result, pack)


def test_scope_includes_both_lists_for_the_shared_ai_automation_ancestor():
    question = "What services are included under AI & Automation?"
    pack = build_evidence_pack(
        ai_automation_results(),
        question=question,
    )
    best = _best_matching_chunk(question, pack)
    scope = _capability_list_scope(question, best, pack)

    assert [chunk["heading"] for chunk in scope] == [
        "AI & Automation > Business Automation > Capabilities listed",
        "AI & Automation > AI Integration > Capabilities listed",
    ]


def test_scope_stays_single_list_for_a_specific_subsection():
    question = (
        "Which technologies and capabilities are included in custom "
        "software development?"
    )
    results = [
        chunk_by_heading("Custom Software Development > Capabilities listed"),
        chunk_by_heading("Web Development > Capabilities listed"),
        chunk_by_heading("Technical Consulting > Capabilities listed"),
    ]
    best = _best_matching_chunk(question, results)
    scope = _capability_list_scope(question, best, results)

    assert [chunk["heading"] for chunk in scope] == [
        "Build & Engineering — Custom Software and Web Development > "
        "Custom Software Development > Capabilities listed"
    ]


def test_ai_automation_answer_is_completed_with_both_child_lists(monkeypatch):
    question = "What services are included under AI & Automation?"
    pack = build_evidence_pack(
        ai_automation_results(),
        question=question,
    )

    # Reproduce the observed model behaviour: only the business-automation
    # bullets with citations, omitting the AI-integration list.
    partial = "\n".join(
        f"- {item} [2]" for item in business_automation_items()
    )
    call_count = install_fake_ollama(monkeypatch, [partial, partial])

    result = generate_answer(question, pack)

    assert call_count["value"] == 2
    for item in business_automation_items() + ai_integration_items():
        assert item in result
    assert "[2]" in result
    assert "[3]" in result
    assert validate_generated_answer(result, pack)


def test_workflow_question_does_not_drop_the_named_item(monkeypatch):
    question = (
        "What services are included under Workflow automation and "
        "orchestration?"
    )
    pack = build_evidence_pack(workflow_results(), question=question)

    # Reproduce the observed answer: three sibling bullets and no workflow.
    siblings = [
        "Data-entry and data-processing automation",
        "CRM and ERP integration",
        "Custom scripts and bots",
    ]
    partial = "\n".join(f"- {item} [1]" for item in siblings)
    call_count = install_fake_ollama(monkeypatch, [partial, partial])

    result = generate_answer(question, pack)

    assert call_count["value"] == 2
    assert "Workflow automation and orchestration" in result
    assert "Data-entry and data-processing automation" not in result
    assert "CRM and ERP integration" not in result
    assert "Custom scripts and bots" not in result
    assert validate_generated_answer(result, pack)


def test_workflow_examples_answer_excludes_unrelated_capability_lists(monkeypatch):
    question = (
        "Explain workflow automation and orchestration services offered by "
        "Zalvantic. Include the specific solutions and examples."
    )
    pack = build_evidence_pack(
        workflow_examples_results(),
        question=question,
    )

    unrelated = (
        "- E-commerce development [6]\n"
        "- SEO and performance [6]\n"
        "- Digital strategy consulting [6]"
    )
    call_count = install_fake_ollama(monkeypatch, [unrelated, unrelated])

    result = generate_answer(question, pack)

    assert call_count["value"] == 2
    assert "Workflow automation and orchestration" in result
    assert "E-commerce development" not in result
    assert "SEO and performance" not in result
    assert "Digital strategy consulting" not in result
    assert validate_generated_answer(result, pack)


def test_named_item_detection_ignores_generic_mentions():
    best = chunk_by_heading("Business Automation > Capabilities listed")

    assert _named_list_items(
        "What services are included under Workflow automation and orchestration?",
        best,
    ) == ["Workflow automation and orchestration"]

    assert _named_list_items(
        "What services are included under AI & Automation?",
        best,
    ) == []
