from rank_bm25 import BM25Okapi

from askz.search import tokenize
from askz.chunking import load_heading_chunks, load_fixed_size_chunks


def search_chunks(
    question,
    strategy="heading",
    top_k=5,
    chunk_size=100,
    overlap=20,
):
    """Search knowledge chunks using BM25 ranking."""

    query_tokens = tokenize(question)

    if not query_tokens:
        return []

    if top_k <= 0:
        return []

    if strategy == "heading":
        chunks = load_heading_chunks()

    elif strategy == "fixed":
        chunks = load_fixed_size_chunks(
            chunk_size=chunk_size,
            overlap=overlap,
        )

    else:
        raise ValueError(
            "strategy must be 'heading' or 'fixed'"
        )

    if not chunks:
        return []

    # Tokenize each chunk for BM25.
    tokenized_corpus = [
        tokenize(chunk["heading"] + " " + chunk["text"])
        for chunk in chunks
    ]

    # Remove chunks that contain no searchable words.
    valid_data = [
        (chunk, tokens)
        for chunk, tokens in zip(chunks, tokenized_corpus)
        if tokens
    ]

    if not valid_data:
        return []

    chunks = [item[0] for item in valid_data]
    tokenized_corpus = [item[1] for item in valid_data]

    # Build the BM25 ranking model.
    bm25 = BM25Okapi(tokenized_corpus)

    scores = bm25.get_scores(query_tokens)

    results = []

    for index, score in enumerate(scores):
        if score <= 0:
            continue

        matched_words = set(query_tokens).intersection(
            tokenized_corpus[index]
        )

        results.append({
            **chunks[index],
            "score": float(score),
            "matched_words": sorted(matched_words),
        })

    results.sort(
        key=lambda item: item["score"],
        reverse=True,
    )

    return results[:top_k]
