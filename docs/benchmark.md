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

---

# Week 4: Hybrid Retrieval Benchmark

## Objective

Evaluate Reciprocal Rank Fusion (RRF) by combining BM25 keyword retrieval
with multilingual vector retrieval. Compare the hybrid configurations against
the Week 3 standalone retrieval methods.

## Evaluation Configuration

- Total questions: 40
- English questions: 30
- Roman Urdu questions: 10
- Retrieval cutoff: Top 5
- Candidate retrieval depth: 20
- RRF constant (k): 60
- Chunking strategy: heading-based
- Vector index: FAISS
- RRF combines ranked lists rather than raw retrieval scores.

## Overall Results

| Configuration | Recall@5 | MRR | Total Time |
|---|---:|---:|---:|
| BM25 | 1.0000 | 1.0000 | 0.03s |
| E5-small | 0.9500 | 0.9250 | 0.55s |
| BM25 + E5-small RRF | 1.0000 | 0.9437 | 0.62s |
| Multilingual-MiniLM | 0.9500 | 0.8583 | 0.53s |
| BM25 + Multilingual-MiniLM RRF | 0.9750 | 0.9750 | 0.66s |

## English Results

30 questions.

| Configuration | Recall@5 | MRR |
|---|---:|---:|
| BM25 | 1.0000 | 1.0000 |
| E5-small | 0.9667 | 0.9333 |
| BM25 + E5-small RRF | 1.0000 | 0.9417 |
| Multilingual-MiniLM | 0.9333 | 0.8528 |
| BM25 + Multilingual-MiniLM RRF | 0.9667 | 0.9667 |

## Roman Urdu Results

10 questions.

| Configuration | Recall@5 | MRR |
|---|---:|---:|
| BM25 | 1.0000 | 1.0000 |
| E5-small | 0.9000 | 0.9000 |
| BM25 + E5-small RRF | 1.0000 | 0.9500 |
| Multilingual-MiniLM | 1.0000 | 0.8750 |
| BM25 + Multilingual-MiniLM RRF | 1.0000 | 1.0000 |

## Findings

- BM25 achieved the highest overall Recall@5 and MRR: 1.0000 for both.
- BM25 retrieved a relevant source at rank 1 for all 40 evaluation questions.
- BM25 + E5-small RRF maintained 1.0000 Recall@5 but had a lower MRR of 0.9437.
- BM25 + Multilingual-MiniLM RRF achieved 0.9750 Recall@5 and 0.9750 MRR.
- E5-based RRF maintained 1.0000 Recall@5 for both English and Roman Urdu.
- MiniLM-based RRF achieved 1.0000 MRR on Roman Urdu, but its English Recall@5 was 0.9667.
- Neither hybrid configuration outperformed BM25 on the overall evaluation metrics.

## Final Configuration

BM25 is selected as the final retrieval configuration for the current
knowledge base and evaluation dataset.

It achieved perfect Recall@5 and MRR while taking approximately 0.03 seconds
for the 40-question BM25 evaluation run. The hybrid configurations introduce
additional retrieval computation without improving the overall evaluation
metrics.

RRF remains implemented as an alternative retrieval strategy and demonstrates
how keyword and semantic rankings can be combined.

A cross-encoder reranker was not added because the current BM25 baseline
already achieved perfect results on this evaluation set. Additional reranking
complexity was not justified by the measured results.

## Timing Notes

Times are total elapsed times reported by the local benchmark run for 40
questions on the development machine. They are environment-dependent and
should not be treated as production latency guarantees. The hybrid timings
include both BM25 and vector retrieval.

## Limitations

- The evaluation contains only 40 questions.
- Only 10 questions are written in Roman Urdu.
- Source-level relevance is measured, not passage-level answer correctness.
- BM25's perfect score may reflect the current dataset and knowledge base;
  it does not guarantee perfect retrieval on unseen questions.
- Timing measurements depend on local hardware, model loading, and runtime
  conditions.
