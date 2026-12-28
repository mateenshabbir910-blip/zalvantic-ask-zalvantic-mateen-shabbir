from askz.bm25_search import search_chunks
from askz.roman_urdu import normalize_roman_urdu


def _chunk_key(chunk):
    """Create a stable identity for a knowledge chunk."""
    return (
        chunk["source"],
        chunk["heading"],
        chunk["text"],
    )


def reciprocal_rank_fusion(
    rankings,
    rrf_k=60,
    top_k=5,
):
    """Combine multiple ranked result lists using RRF."""

    if top_k <= 0:
        return []

    if rrf_k <= 0:
        raise ValueError("rrf_k must be greater than zero")

    fused = {}

    for ranking in rankings:
        seen = set()

        for rank, chunk in enumerate(ranking, start=1):
            key = _chunk_key(chunk)

            # Avoid counting duplicate chunks twice in one ranking.
            if key in seen:
                continue

            seen.add(key)

            if key not in fused:
                fused[key] = {
                    **chunk,
                    "rrf_score": 0.0,
                    "bm25_rank": None,
                    "vector_rank": None,
                }

            fused[key]["rrf_score"] += 1 / (rrf_k + rank)

    results = list(fused.values())

    results.sort(
        key=lambda item: item["rrf_score"],
        reverse=True,
    )

    return results[:top_k]


def hybrid_search(
    question,
    semantic_index,
    top_k=5,
    candidate_k=20,
    rrf_k=60,
):
    """Combine BM25 and semantic retrieval using RRF."""

    if not question or not question.strip():
        return []

    if top_k <= 0 or candidate_k <= 0:
        return []

    if rrf_k <= 0:
        raise ValueError("rrf_k must be greater than zero")

    normalized_question = normalize_roman_urdu(question)

    bm25_results = search_chunks(
        normalized_question,
        strategy="heading",
        top_k=candidate_k,
    )

    vector_results = semantic_index.search(
        normalized_question,
        top_k=candidate_k,
    )

    results = reciprocal_rank_fusion(
        [bm25_results, vector_results],
        rrf_k=rrf_k,
        top_k=top_k,
    )

    # Record the rank contributed by each retriever.
    for result in results:
        key = _chunk_key(result)

        for rank, chunk in enumerate(bm25_results, start=1):
            if _chunk_key(chunk) == key:
                result["bm25_rank"] = rank
                break

        for rank, chunk in enumerate(vector_results, start=1):
            if _chunk_key(chunk) == key:
                result["vector_rank"] = rank
                break

    return results
