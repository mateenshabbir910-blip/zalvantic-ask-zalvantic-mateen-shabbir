from importlib import import_module


def test_hybrid_search_normalizes_query_for_both_retrievers(monkeypatch):
    hybrid_module = import_module("askz.hybrid_search")

    received_bm25 = []
    received_semantic = []

    def fake_bm25(question, strategy, top_k):
        received_bm25.append(question)
        return []

    class FakeSemanticIndex:
        def search(self, question, top_k):
            received_semantic.append(question)
            return []

    monkeypatch.setattr(
        hybrid_module,
        "search_chunks",
        fake_bm25,
    )

    hybrid_module.hybrid_search(
        "Zalvantic kia services provide krta hai",
        FakeSemanticIndex(),
    )

    expected = "zalvantic kya services provide karta hai"

    assert received_bm25 == [expected]
    assert received_semantic == [expected]
