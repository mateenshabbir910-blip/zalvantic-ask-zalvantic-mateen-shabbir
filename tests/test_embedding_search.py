import numpy as np
import pytest

from askz.embedding_search import (
    E5_MODEL,
    MINILM_MODEL,
    SemanticSearchIndex,
)


class FakeSentenceTransformer:
    """Mock embedding model; does not download a real model."""

    def __init__(self, model_name, device):
        self.model_name = model_name
        self.device = device
        self.encoded_texts = []

    def encode(self, sentences, **kwargs):
        self.encoded_texts.append(sentences)

        if len(sentences) == 2:
            return np.array([
                [1.0, 0.0],
                [0.0, 1.0],
            ], dtype=np.float32)

        return np.array([[1.0, 0.0]], dtype=np.float32)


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
    ]


def create_index(monkeypatch, model_name, chunks):
    monkeypatch.setattr(
        "askz.embedding_search.SentenceTransformer",
        FakeSentenceTransformer,
    )

    return SemanticSearchIndex(model_name, chunks=chunks)


def test_unsupported_model_raises_error():
    with pytest.raises(ValueError, match="Unsupported"):
        SemanticSearchIndex("unsupported-model", chunks=[{"text": "test"}])


def test_empty_chunks_raise_error(monkeypatch):
    monkeypatch.setattr(
        "askz.embedding_search.SentenceTransformer",
        FakeSentenceTransformer,
    )

    with pytest.raises(ValueError, match="no chunks"):
        SemanticSearchIndex(E5_MODEL, chunks=[])


def test_e5_uses_passage_and_query_prefixes(monkeypatch, sample_chunks):
    engine = create_index(monkeypatch, E5_MODEL, sample_chunks)

    passage_texts = engine.model.encoded_texts[0]

    assert all(text.startswith("passage: ") for text in passage_texts)

    results = engine.search("AI automation")

    query_texts = engine.model.encoded_texts[1]

    assert query_texts == ["query: AI automation"]
    assert results[0]["source"] == "ai_automation.md"


def test_minilm_does_not_use_prefixes(monkeypatch, sample_chunks):
    engine = create_index(monkeypatch, MINILM_MODEL, sample_chunks)

    passage_texts = engine.model.encoded_texts[0]

    assert all(not text.startswith("passage: ") for text in passage_texts)

    engine.search("Python backend")

    query_texts = engine.model.encoded_texts[1]

    assert query_texts == ["Python backend"]


def test_search_returns_ranked_chunks_and_scores(monkeypatch, sample_chunks):
    engine = create_index(monkeypatch, MINILM_MODEL, sample_chunks)

    results = engine.search("AI automation", top_k=5)

    assert len(results) == 2
    assert results[0]["source"] == "ai_automation.md"
    assert results[1]["source"] == "python_backend.md"
    assert results[0]["score"] > results[1]["score"]
    assert isinstance(results[0]["score"], float)


def test_empty_query_and_invalid_top_k_return_empty_list(
    monkeypatch,
    sample_chunks,
):
    engine = create_index(monkeypatch, MINILM_MODEL, sample_chunks)

    assert engine.search("") == []
    assert engine.search("   ") == []
    assert engine.search("AI automation", top_k=0) == []
    assert engine.search("AI automation", top_k=-1) == []
