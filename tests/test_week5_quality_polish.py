"""Focused regressions for the Week 5 Q7 and Q12 polish.

Q7 must include the FastAPI parent introduction ("high-performance APIs")
without losing the four capability-list items. Q12 must split one merged
capability sentence into one readable bullet per item, preserving citations.
"""

from askz.chunking import load_heading_chunks
from askz.generation import (
    _best_matching_chunk,
    _build_complete_list_answer,
    _format_merged_capability_bullets,
    answer_omits_specific_evidence,
    validate_generated_answer,
    validate_roman_urdu_answer,
)
from askz.retrieval import _named_category_prefixes, build_evidence_pack


FASTAPI_QUERY = "What capabilities are listed for FastAPI development?"
AI_INTEGRATION_QUERY = "AI integration mein kya kya shamil hai?"

FASTAPI_CAPABILITIES = (
    "FastAPI application development",
    "Asynchronous programming and concurrency",
    "Pydantic validation and serialization",
    "JWT authentication and security practices",
)

AI_INTEGRATION_ITEMS = (
    "LLM and chatbot integration, including platforms such as OpenAI and Anthropic",
    "Retrieval-Augmented Generation (RAG) systems",
    "Computer vision and image analysis",
    "Predictive analytics and machine-learning models",
)


def all_chunks():
    return load_heading_chunks()


def chunk_by_heading(chunks, heading):
    for chunk in chunks:
        if chunk.get("heading") == heading:
            return chunk

    raise AssertionError(f"Missing chunk: {heading}")


def test_q7_generic_capabilities_heading_is_not_a_named_category():
    prefixes = _named_category_prefixes(FASTAPI_QUERY, all_chunks())

    assert ("Python Backend", "FastAPI Development") in prefixes
    assert all(
        prefix[-1].strip().lower() != "capabilities listed"
        for prefix in prefixes
    )


def test_q7_evidence_pack_adds_fastapi_parent_even_at_capacity():
    chunks = all_chunks()
    fastapi_list = chunk_by_heading(
        chunks,
        "Python Backend > FastAPI Development > Capabilities listed",
    )
    flask_list = chunk_by_heading(
        chunks,
        "Python Backend > Flask Development > Capabilities listed",
    )

    pack = build_evidence_pack(
        [fastapi_list, flask_list],
        question=FASTAPI_QUERY,
        max_chunks=3,
    )
    headings = [chunk.get("heading") for chunk in pack]

    assert "Python Backend > FastAPI Development" in headings


def test_q7_complete_answer_includes_parent_fact_and_all_capabilities():
    chunks = all_chunks()
    pack = [
        chunk
        for chunk in chunks
        if chunk.get("source") == "python_backend.md"
    ]
    best = _best_matching_chunk(FASTAPI_QUERY, pack)

    answer = _build_complete_list_answer(FASTAPI_QUERY, pack, best, False)

    assert answer
    assert validate_generated_answer(answer, pack)
    assert "high-performance apis" in answer.lower()

    for item in FASTAPI_CAPABILITIES:
        assert item.lower() in answer.lower()


def test_unrelated_capability_answers_do_not_gain_parent_intro():
    chunks = all_chunks()

    for query, source, parent_heading in (
        (
            "What features can Zalvantic build into SaaS platforms?",
            "custom_software.md",
            "Build & Engineering — Custom Software and Web Development > "
            "SaaS Development",
        ),
        (
            "What branding services does Zalvantic provide?",
            "design_brand.md",
            "Design & Brand > Branding",
        ),
    ):
        pack = [
            chunk
            for chunk in chunks
            if chunk.get("source") == source
        ]
        best = _best_matching_chunk(query, pack)
        answer = _build_complete_list_answer(query, pack, best, False)
        parent_text = next(
            chunk["text"]
            for chunk in pack
            if chunk.get("heading") == parent_heading
        )

        assert answer
        assert parent_text.lower() not in answer.lower()


def test_q7_omission_detection_requires_the_parent_intro():
    chunks = all_chunks()
    pack = [
        chunk
        for chunk in chunks
        if chunk.get("source") == "python_backend.md"
    ]
    without_parent = "\n".join(
        f"- {item} [1]" for item in FASTAPI_CAPABILITIES
    )
    with_parent = (
        without_parent
        + "\n- Zalvantic describes building high-performance APIs with "
        "FastAPI. [2]"
    )

    assert answer_omits_specific_evidence(
        FASTAPI_QUERY,
        without_parent,
        pack,
    )
    assert not answer_omits_specific_evidence(
        FASTAPI_QUERY,
        with_parent,
        pack,
    )


def test_q12_merged_bullet_is_split_and_citations_preserved():
    chunks = all_chunks()
    prose = chunk_by_heading(chunks, "AI & Automation > AI Integration")
    capability_list = chunk_by_heading(
        chunks,
        "AI & Automation > AI Integration > Capabilities listed",
    )
    pack = [prose, capability_list]

    merged = (
        "- Zalvantic AI integration mein large language models (LLMs), "
        "machine-learning pipelines, aur intelligent automation ko products "
        "aur business workflows mein shamil karta hai. [1]\n"
        "- LLM aur chatbot integration, jaise ki OpenAI aur Anthropic "
        "Retrieval-Augmented Generation (RAG) systems Computer vision aur "
        "image analysis Predictive analytics aur machine-learning models ke "
        "liye platforms hain. [2]"
    )

    answer = _format_merged_capability_bullets(merged, pack, prose)
    lines = answer.splitlines()

    assert len(lines) == 5
    assert validate_roman_urdu_answer(answer, pack)

    for item in AI_INTEGRATION_ITEMS:
        matching = [line for line in lines if item in line]
        assert len(matching) == 1
        assert "[2]" in matching[0]


def test_q12_single_capability_bullet_is_left_unchanged():
    chunks = all_chunks()
    prose = chunk_by_heading(chunks, "AI & Automation > AI Integration")
    capability_list = chunk_by_heading(
        chunks,
        "AI & Automation > AI Integration > Capabilities listed",
    )
    pack = [prose, capability_list]
    single = f"- {AI_INTEGRATION_ITEMS[0]} [2]"

    assert (
        _format_merged_capability_bullets(single, pack, prose)
        == single
    )
