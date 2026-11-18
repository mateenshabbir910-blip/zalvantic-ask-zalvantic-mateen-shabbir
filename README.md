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
- Embeddings
- SQLite

## Project Status

Week 1: Knowledge Base and CLI Search completed.

## Week 2: Chunking and BM25 Search

Implemented two chunking strategies:
- Heading-based chunking
- Fixed-size chunking with overlap

Added BM25 ranking using rank-bm25.

### Run tests

    PYTHONPATH=src python -m pytest -q

Result: 16 tests passed.

### Run evaluation

    python eval/evaluate_bm25.py

### Hit@3 Results

| Strategy | Hit@3 |
|---|---:|
| Heading-based | 100% |
| Fixed-size with overlap | 100% |

Both strategies achieved equal Hit@3 scores.
