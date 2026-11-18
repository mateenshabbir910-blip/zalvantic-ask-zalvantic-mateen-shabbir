import pytest

from askz.hybrid_search import (
    hybrid_search,
    reciprocal_rank_fusion,
)


@pytest.fixture
def sample_chunks():
    return [
        {
            "source": "ai_automation.md",
            "heading": "AI Automation",
            "text": "AI automation services.",
        },
        {
            "source": "python_backend.md",
            "heading": "Python Backend",
            "text": "Python backend development.",
        },
        {
            "source": "design_brand.md",
            "heading": "Brand Design",
            "text": "Brand identity services.",
        },
    ]


def test_rrf_combines_two_rankings(sample_chunks):
    bm25 = [sample_chunks[0], sample_chunks[1]]
    vector = [sample_chunks[1], sample_chunks[2]]

    results = reciprocal_rank_fusion(
        [bm25, vector],
        rrf_k=60,
        top_k=3,
    )

    assert results[0]["source"] == "python_backend.md"
    assert len(results) == 3


def test_rrf_rewards_chunks_found_by_both_searches(sample_chunks):
    bm25 = [sample_chunks[0], sample_chunks[1]]
    vector = [sample_chunks[1], sample_chunks[0]]

    results = reciprocal_rank_fusion(
        [bm25, vector],
        top_k=2,
    )

    assert results[0]["rrf_score"] == pytest.approx(
        1 / 61 + 1 / 62
    )
    assert results[1]["rrf_score"] == pytest.approx(
        1 / 61 + 1 / 62
    )


def test_rrf_removes_duplicate_chunks(sample_chunks):
    duplicate = [sample_chunks[0], sample_chunks[0]]

    results = reciprocal_rank_fusion(
        [duplicate],
        top_k=5,
    )

    assert len(results) == 1


def test_rrf_handles_empty_rankings():
    assert reciprocal_rank_fusion([[], []]) == []


def test_rrf_validates_k():
    with pytest.raises(ValueError, match="rrf_k"):
        reciprocal_rank_fusion([], rrf_k=0)


def test_hybrid_search_combines_retrievers(
    monkeypatch,
    sample_chunks,
):
    from askz import hybrid_search as hybrid_module

    bm25 = [sample_chunks[0], sample_chunks[1]]
    vector = [sample_chunks[1], sample_chunks[2]]

    monkeypatch.setattr(
        hybrid_module,
        "search_chunks",
        lambda *args, **kwargs: bm25,
    )

    class FakeSemanticIndex:
        def search(self, question, top_k):
            assert question == "AI automation"
            assert top_k == 20
            return vector

    results = hybrid_search(
        "AI automation",
        FakeSemanticIndex(),
        top_k=3,
    )

    assert len(results) == 3
    assert results[0]["source"] == "python_backend.md"
    assert results[0]["bm25_rank"] == 2
    assert results[0]["vector_rank"] == 1


def test_hybrid_search_handles_empty_query():
    class FakeSemanticIndex:
        def search(self, question, top_k):
            return []

    assert hybrid_search(
        "",
        FakeSemanticIndex(),
    ) == []


def test_hybrid_search_rejects_invalid_rrf_constant():
    class FakeSemanticIndex:
        def search(self, question, top_k):
            return []

    with pytest.raises(ValueError, match="rrf_k"):
        hybrid_search(
            "AI automation",
            FakeSemanticIndex(),
            rrf_k=0,
        )
