import sys
from pathlib import Path

# Allow tests to import our project package
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from askz.search import (
    tokenize,
    extract_passages,
    search_knowledge_base,
)


def test_tokenize_removes_stopwords():
    result = tokenize("Does Zalvantic offer FastAPI development?")

    assert result == ["offer", "fastapi", "development"]


def test_extract_passages_preserves_heading(tmp_path):
    file_path = tmp_path / "python_backend.md"

    file_path.write_text(
        "# Python Backend\n\n"
        "## FastAPI Development\n\n"
        "Build APIs with FastAPI.",
        encoding="utf-8",
    )

    passages = extract_passages(file_path)

    assert len(passages) == 1
    assert passages[0]["heading"] == (
        "Python Backend > FastAPI Development"
    )
    assert "Build APIs with FastAPI" in passages[0]["text"]


def test_search_returns_relevant_passage(tmp_path, monkeypatch):
    file_path = tmp_path / "python_backend.md"

    file_path.write_text(
        "# Python Backend\n\n"
        "FastAPI development for building APIs.",
        encoding="utf-8",
    )

    monkeypatch.setattr(
        "askz.search.DATA_DIR",
        tmp_path,
    )

    results = search_knowledge_base("FastAPI development")

    assert len(results) > 0
    assert results[0]["source"] == "python_backend.md"
    assert "fastapi" in results[0]["matched_words"]


def test_search_returns_empty_for_stopwords_only_query(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "askz.search.DATA_DIR",
        tmp_path,
    )

    results = search_knowledge_base("what is the")

    assert results == []


def test_search_returns_empty_when_no_match(tmp_path, monkeypatch):
    file_path = tmp_path / "python_backend.md"

    file_path.write_text(
        "# Python Backend\n\n"
        "FastAPI development for building APIs.",
        encoding="utf-8",
    )

    monkeypatch.setattr(
        "askz.search.DATA_DIR",
        tmp_path,
    )

    results = search_knowledge_base("medical treatment")

    assert results == []
