# Ask Zalvantic

An AI-powered sales and support assistant for Zalvantic.

## Project Goals

- Answer questions using Zalvantic's knowledge base.
- Retrieve relevant information with search and retrieval techniques.
- Support English and Roman Urdu.
- Provide source-grounded answers.
- Refuse unsupported or restricted questions.

## Technology

- Python
- FastAPI
- Information Retrieval
- BM25
- Sentence Transformers
- FAISS
- SQLite

## Week 1: Knowledge Base and Keyword Search

Implemented the initial knowledge base and keyword-based search.

- Six Markdown knowledge base documents.
- English and Roman Urdu query support.
- 40 evaluation questions.
- Recall@5 evaluation.

## Week 2: Chunking and BM25 Search

Implemented two chunking strategies:

- Heading-based chunking
- Fixed-size chunking with overlap

Added BM25 ranking using `rank-bm25`.

### Week 2 Evaluation

| Strategy | Hit@3 |
|---|---:|
| Heading-based | 100% |
| Fixed-size with overlap | 100% |

Both strategies achieved equal Hit@3 scores.

## Week 3: Semantic Search with Embeddings

Implemented semantic retrieval using two multilingual embedding models and FAISS.

### Embedding Models

1. `intfloat/multilingual-e5-small`
2. `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`

Implementation details:

- Heading-based knowledge chunks.
- 384-dimensional embeddings.
- Normalized embeddings.
- FAISS `IndexFlatIP` similarity search.
- E5 query and passage prefixes.
- MPS acceleration when available, otherwise CPU.

### Evaluation Dataset

- 40 questions.
- 30 English questions.
- 10 Roman Urdu questions.
- Top 5 retrieval results.

### Overall Benchmark

| Retrieval Method | Recall@5 | MRR |
|---|---:|---:|
| BM25 | 1.0000 | 1.0000 |
| E5-small | 0.9500 | 0.9250 |
| Multilingual-MiniLM | 0.9500 | 0.8583 |

BM25 achieved the strongest overall results on the current evaluation dataset.

See [docs/benchmark.md](docs/benchmark.md) for the full methodology, language-wise results, findings, and limitations.

## Installation

Create and activate a virtual environment:

    python -m venv .venv
    source .venv/bin/activate

Install dependencies:

    pip install -r requirements.txt

## Run Tests

    PYTHONPATH=src python -m pytest -q

## Run Evaluations

BM25 evaluation:

    python eval/evaluate_bm25.py

Embedding evaluation:

    python eval/evaluate_embeddings.py

The embedding evaluation downloads the selected models on their first run.

## Project Status

- Week 1: Knowledge base and keyword search completed.
- Week 2: Chunking and BM25 retrieval completed.
- Week 3: Semantic search, FAISS indexing, and benchmark completed.
- Week 4: Hybrid retrieval and reranking planned.
