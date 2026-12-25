import pytest

from askz.chunking import chunk_by_heading, load_heading_chunks
from askz.generation import format_context
from askz.retrieval import (
    build_evidence_pack,
    retrieve_evidence_pack,
)


def _chunk_with_heading(chunks, heading_suffix):
    for chunk in chunks:
        if chunk["heading"].endswith(heading_suffix):
            return chunk

    raise AssertionError(f"Missing chunk heading: {heading_suffix}")


def test_heading_chunks_keep_legacy_fields_and_add_structure(tmp_path):
    file_path = tmp_path / "sample.md"
    file_path.write_text(
        "# Python Backend\n\n"
        "Python backend services.\n\n"
        "## FastAPI Development\n\n"
        "FastAPI builds APIs.\n\n"
        "### Capabilities listed\n\n"
        "JWT authentication.\n",
        encoding="utf-8",
    )

    chunks = chunk_by_heading(file_path)

    assert len(chunks) == 3

    root, parent, child = chunks

    # Legacy contract is unchanged.
    assert root["source"] == "sample.md"
    assert root["heading"] == "Python Backend"
    assert root["text"] == "Python backend services."

    assert parent["heading"] == "Python Backend > FastAPI Development"
    assert parent["text"] == "FastAPI builds APIs."

    # Structural metadata is additive.
    assert root["parent_id"] is None
    assert parent["chunk_id"] == (
        "sample.md::Python Backend > FastAPI Development"
    )
    assert parent["parent_id"] == root["chunk_id"]
    assert parent["heading_path"] == [
        "Python Backend",
        "FastAPI Development",
    ]
    assert parent["level"] == 2
    assert parent["is_capability_list"] is False

    assert child["parent_id"] == parent["chunk_id"]
    assert child["level"] == 3
    assert child["is_capability_list"] is True
    assert child["order"] == 2


def test_chunk_ids_are_unique_across_knowledge_base():
    chunks = load_heading_chunks()
    chunk_ids = [chunk["chunk_id"] for chunk in chunks]

    assert len(chunk_ids) == len(set(chunk_ids))
    assert all(chunk["source"] for chunk in chunks)


TARGET_SECTIONS = [
    (
        "Build & Engineering — Custom Software and Web Development "
        "> SaaS Development",
        "SaaS Development > Capabilities listed",
        ["Multi-tenant architecture", "Subscription and billing management"],
    ),
    (
        "Design & Brand > UI/UX Design",
        "UI/UX Design > Capabilities listed",
        ["User research and personas", "Wireframing and prototyping"],
    ),
    (
        "Design & Brand > Branding",
        "Branding > Capabilities listed",
        ["Logos and visual identity", "Social-media branding"],
    ),
    (
        "AI & Automation > Business Automation",
        "Business Automation > Capabilities listed",
        ["Workflow automation", "Custom scripts and bots"],
    ),
]


@pytest.mark.parametrize(
    "parent_heading_suffix,child_heading_suffix,expected_phrases",
    TARGET_SECTIONS,
)
def test_parent_section_expands_to_its_capability_child(
    parent_heading_suffix,
    child_heading_suffix,
    expected_phrases,
):
    chunks = load_heading_chunks()
    parent = _chunk_with_heading(chunks, parent_heading_suffix)

    pack = build_evidence_pack([parent], chunks=chunks)

    headings = [chunk["heading"] for chunk in pack]
    text = " ".join(chunk["text"] for chunk in pack)

    assert headings[0] == parent["heading"]
    assert any(
        heading.endswith(child_heading_suffix)
        for heading in headings
    )

    for phrase in expected_phrases:
        assert phrase in text

    child = next(
        chunk for chunk in pack
        if chunk["heading"].endswith(child_heading_suffix)
    )
    assert child["is_capability_list"] is True
    assert child["expanded"] is True
    assert child["expansion_reason"] == (
        f"capability_child_of:{parent['chunk_id']}"
    )


def test_expansion_is_gated_by_section_relevance():
    chunks = load_heading_chunks()
    branding = _chunk_with_heading(chunks, "Design & Brand > Branding")
    uiux = _chunk_with_heading(chunks, "Design & Brand > UI/UX Design")

    pack = build_evidence_pack(
        [branding, uiux],
        chunks=chunks,
        question="What branding services does Zalvantic provide?",
    )

    headings = [chunk["heading"] for chunk in pack]

    assert any(
        heading.endswith("Branding > Capabilities listed")
        for heading in headings
    )
    assert not any(
        heading.endswith("UI/UX Design > Capabilities listed")
        for heading in headings
    )


def test_expansion_gate_supports_roman_urdu_questions():
    chunks = load_heading_chunks()
    branding = _chunk_with_heading(chunks, "Design & Brand > Branding")
    uiux = _chunk_with_heading(chunks, "Design & Brand > UI/UX Design")

    pack = build_evidence_pack(
        [branding, uiux],
        chunks=chunks,
        question="Zalvantic branding mein kya services deta hai?",
    )

    headings = [chunk["heading"] for chunk in pack]

    assert any(
        heading.endswith("Branding > Capabilities listed")
        for heading in headings
    )
    assert not any(
        heading.endswith("UI/UX Design > Capabilities listed")
        for heading in headings
    )


def test_capability_child_pulls_in_parent_introduction():
    chunks = load_heading_chunks()
    child = _chunk_with_heading(
        chunks,
        "Branding > Capabilities listed",
    )

    pack = build_evidence_pack([child], chunks=chunks)

    headings = [chunk["heading"] for chunk in pack]

    assert headings[0] == child["heading"]
    assert any(
        heading.endswith("Design & Brand > Branding")
        for heading in headings
    )


def test_expansion_does_not_duplicate_selected_child():
    chunks = load_heading_chunks()
    parent = _chunk_with_heading(
        chunks,
        "AI & Automation > Business Automation",
    )
    child = _chunk_with_heading(
        chunks,
        "AI & Automation > Business Automation > Capabilities listed",
    )

    pack = build_evidence_pack([parent, child], chunks=chunks)

    child_ids = [
        chunk["chunk_id"]
        for chunk in pack
        if chunk.get("is_capability_list")
        and chunk["chunk_id"] == child["chunk_id"]
    ]

    assert len(child_ids) == 1


def test_evidence_pack_respects_chunk_budget():
    chunks = load_heading_chunks()
    parent = _chunk_with_heading(
        chunks,
        "Build & Engineering — Custom Software and Web Development "
        "> Custom Software Development",
    )
    other = _chunk_with_heading(
        chunks,
        "AI & Automation > Overview",
    )

    pack = build_evidence_pack(
        [parent, other],
        chunks=chunks,
        max_chunks=2,
    )

    assert len(pack) == 2


def test_evidence_pack_respects_character_budget():
    chunks = load_heading_chunks()
    parent = _chunk_with_heading(
        chunks,
        "AI & Automation > Business Automation",
    )
    other = _chunk_with_heading(
        chunks,
        "Python Backend > Overview",
    )

    first_length = len(parent["text"].strip())

    pack = build_evidence_pack(
        [parent, other],
        chunks=chunks,
        max_chars=first_length + 5,
    )

    assert pack[0]["chunk_id"] == parent["chunk_id"]
    assert len(pack) == 1


def test_empty_results_and_invalid_budgets_return_empty():
    chunks = load_heading_chunks()

    assert build_evidence_pack([], chunks=chunks) == []
    assert build_evidence_pack(
        [chunks[0]],
        chunks=chunks,
        max_chunks=0,
    ) == []
    assert build_evidence_pack(
        [chunks[0]],
        chunks=chunks,
        max_chars=0,
    ) == []


def test_retrieve_evidence_pack_expands_hybrid_results(monkeypatch):
    chunks = load_heading_chunks()
    parent = _chunk_with_heading(
        chunks,
        "Design & Brand > Branding",
    )
    captured = {}

    def fake_hybrid_search(question, semantic_index, **kwargs):
        captured["question"] = question
        captured["kwargs"] = kwargs
        return [parent]

    monkeypatch.setattr(
        "askz.retrieval.hybrid_search",
        fake_hybrid_search,
    )

    pack = retrieve_evidence_pack(
        "What branding services does Zalvantic provide?",
        semantic_index=object(),
        top_k=5,
    )

    assert captured["question"] == (
        "What branding services does Zalvantic provide?"
    )
    assert captured["kwargs"]["top_k"] == 5
    assert any(
        chunk["heading"].endswith("Branding > Capabilities listed")
        for chunk in pack
    )


def test_format_context_includes_section_heading():
    context = format_context([
        {
            "source": "design_brand.md",
            "heading": "Design & Brand > Branding > Capabilities listed",
            "text": "Logos and visual identity.",
        }
    ])

    assert "[1]" in context
    assert "Logos and visual identity." in context
    assert "Source: design_brand.md" in context
    assert (
        "Section: Design & Brand > Branding > Capabilities listed"
        in context
    )


def test_format_context_without_heading_keeps_legacy_format():
    context = format_context([
        {
            "source": "design_brand.md",
            "text": "Logos and visual identity.",
        }
    ])

    assert context == (
        "[1] Logos and visual identity. (Source: design_brand.md)"
    )
