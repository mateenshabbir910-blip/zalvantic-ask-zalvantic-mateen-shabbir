# Week 3: Semantic Search Benchmark

## Objective
Compare BM25 keyword retrieval with two multilingual embedding models using FAISS.
All methods use the same heading-based chunks.

## Dataset
- Total questions: 40
- English: 30
- Roman Urdu: 10
- Knowledge base documents: 6
- Retrieval cutoff: Top 5

## Models
| Model | Configuration |
|---|---|
| BM25 | rank-bm25, heading chunks |
| E5-small | intfloat/multilingual-e5-small, 384 dimensions |
| Multilingual-MiniLM | paraphrase-multilingual-MiniLM-L12-v2, 384 dimensions |

Both embedding models use normalized embeddings and FAISS IndexFlatIP.
E5 uses query and passage prefixes.

## Overall Results
| Model | Recall@5 | MRR |
|---|---:|---:|
| BM25 | 1.0000 | 1.0000 |
| E5-small | 0.9500 | 0.9250 |
| Multilingual-MiniLM | 0.9500 | 0.8583 |

## English Results
30 questions.

| Model | Recall@5 | MRR |
|---|---:|---:|
| BM25 | 1.0000 | 1.0000 |
| E5-small | 0.9667 | 0.9333 |
| Multilingual-MiniLM | 0.9333 | 0.8528 |

## Roman Urdu Results
10 questions.

| Model | Recall@5 | MRR |
|---|---:|---:|
| BM25 | 1.0000 | 1.0000 |
| E5-small | 0.9000 | 0.9000 |
| Multilingual-MiniLM | 1.0000 | 0.8750 |

## Metrics

Recall@5 measures the proportion of expected relevant sources found
within the top five results.

MRR measures the average reciprocal rank of the first relevant result.

The current dataset has one expected source per question, so source-level
Recall@5 is equivalent to Hit@5.

## Findings
- BM25 achieved the best overall Recall@5 and MRR.
- E5-small achieved 95% overall Recall@5.
- Multilingual-MiniLM achieved 95% overall Recall@5.
- BM25 achieved 100% Recall@5 for both English and Roman Urdu.
- E5 performed better on English than Roman Urdu questions.
- MiniLM achieved 100% Roman Urdu Recall@5, but lower MRR than BM25.

## Conclusion
BM25 is the strongest method on the current 40-question dataset.

Neither embedding model outperformed BM25 overall. Week 4 will test
whether combining keyword and semantic retrieval using Reciprocal Rank
Fusion improves the results.

## Limitations
- Only 40 questions were evaluated.
- Only 10 questions use Roman Urdu.
- Results may not generalize to larger datasets.
- Evaluation measures source-level relevance, not passage-level correctness.
