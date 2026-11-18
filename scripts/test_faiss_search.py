from askz.embedding_search import E5_MODEL, SemanticSearchIndex

print("Building E5 semantic search index...")

search_engine = SemanticSearchIndex(E5_MODEL)

print("\nIndex results:")
print("Device:", search_engine.device)
print("Total chunks:", len(search_engine.chunks))
print("Embedding dimensions:", search_engine.embedding_dimension)
print("FAISS indexed vectors:", search_engine.index.ntotal)

question = "What services does Zalvantic provide?"
results = search_engine.search(question, top_k=5)

print("\nQuestion:", question)

for rank, result in enumerate(results, start=1):
    print(f"\nRank {rank}")
    print("Source:", result["source"])
    print("Heading:", result["heading"])
    print("Score:", round(result["score"], 4))
    print("Text:", result["text"][:250])

assert search_engine.index.ntotal == len(search_engine.chunks)
assert search_engine.embedding_dimension == 384
assert len(results) == min(5, len(search_engine.chunks))

print("\nFAISS SEMANTIC SEARCH TEST: PASSED")
