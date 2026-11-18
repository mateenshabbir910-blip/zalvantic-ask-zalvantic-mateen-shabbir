from askz.bm25_search import search_chunks


def test_heading_search_returns_relevant_chunk(monkeypatch):
    chunks = [
        {
            "source": "python_backend.md",
            "heading": "FastAPI Development",
            "text": "Zalvantic builds APIs using FastAPI.",
        },
        {
            "source": "design_brand.md",
            "heading": "Brand Design",
            "text": "Brand identity and visual design services.",
        },
        {
            "source": "ai_automation.md",
            "heading": "AI Automation",
            "text": "Business workflow automation using AI.",
        },
    ]

    monkeypatch.setattr(
        "askz.bm25_search.load_heading_chunks",
        lambda: chunks,
    )

    results = search_chunks(
        "FastAPI development",
        strategy="heading",
        top_k=3,
    )

    assert results
    assert results[0]["source"] == "python_backend.md"


def test_fixed_strategy_uses_fixed_chunks(monkeypatch):
    chunks = [
        {
            "source": "python_backend.md",
            "heading": "FastAPI",
            "text": "FastAPI development services.",
        },
        {
            "source": "design_brand.md",
            "heading": "Design",
            "text": "Visual branding services.",
        },
        {
            "source": "ai_automation.md",
            "heading": "Automation",
            "text": "AI workflow automation.",
        },
    ]

    captured = {}

    def fake_loader(chunk_size, overlap):
        captured["chunk_size"] = chunk_size
        captured["overlap"] = overlap
        return chunks

    monkeypatch.setattr(
        "askz.bm25_search.load_fixed_size_chunks",
        fake_loader,
    )

    results = search_chunks(
        "FastAPI development",
        strategy="fixed",
        top_k=3,
        chunk_size=50,
        overlap=10,
    )

    assert results
    assert captured["chunk_size"] == 50
    assert captured["overlap"] == 10


def test_stopword_only_query_returns_empty():
    results = search_chunks("the is and", strategy="heading")

    assert results == []


def test_invalid_strategy_raises_error():
    try:
        search_chunks("FastAPI development", strategy="invalid")
    except ValueError as error:
        assert "strategy must be" in str(error)
    else:
        assert False, "Expected ValueError"


def test_no_matching_query_returns_empty(monkeypatch):
    chunks = [
        {
            "source": "python_backend.md",
            "heading": "FastAPI",
            "text": "FastAPI API development.",
        },
        {
            "source": "design_brand.md",
            "heading": "Design",
            "text": "Brand identity and visual design.",
        },
        {
            "source": "ai_automation.md",
            "heading": "Automation",
            "text": "AI workflow automation.",
        },
    ]

    monkeypatch.setattr(
        "askz.bm25_search.load_heading_chunks",
        lambda: chunks,
    )

    results = search_chunks(
        "quantum computing",
        strategy="heading",
    )

    assert results == []
