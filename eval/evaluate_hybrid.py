import gc
import json
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import torch

from askz.bm25_search import search_chunks
from askz.embedding_search import E5_MODEL, MINILM_MODEL, SemanticSearchIndex
from askz.hybrid_search import hybrid_search


QUESTIONS_FILE = PROJECT_ROOT / "eval" / "questions.json"
OUTPUT_FILE = PROJECT_ROOT / "eval" / "hybrid_results.json"
TOP_K = 5
CANDIDATE_K = 20
RRF_K = 60

with QUESTIONS_FILE.open(encoding="utf-8") as file:
    questions = json.load(file)


def calculate_metrics(question_set, rankings):
    total_recall = 0
    total_mrr = 0
    details = []

    for question, results in zip(question_set, rankings):
        expected = set(question["expected_sources"])
        retrieved = [item["source"] for item in results[:TOP_K]]

        recall = (
            len(expected & set(retrieved)) / len(expected)
            if expected else 0
        )

        reciprocal_rank = 0
        for rank, source in enumerate(retrieved, start=1):
            if source in expected:
                reciprocal_rank = 1 / rank
                break

        total_recall += recall
        total_mrr += reciprocal_rank

        details.append({
            "id": question["id"],
            "language": question["language"],
            "question": question["question"],
            "recall_at_5": recall,
            "reciprocal_rank": reciprocal_rank,
            "expected_sources": sorted(expected),
            "retrieved_sources": retrieved,
        })

    count = len(question_set)

    return {
        "recall_at_5": total_recall / count if count else 0,
        "mrr": total_mrr / count if count else 0,
        "details": details,
    }


def evaluate_bm25():
    print("\n========== BM25 ==========")
    rankings = []
    start = time.perf_counter()

    for number, question in enumerate(questions, start=1):
        rankings.append(
            search_chunks(
                question["question"],
                strategy="heading",
                top_k=TOP_K,
            )
        )
        print(f"BM25: {number}/{len(questions)}", end="\r")

    elapsed = time.perf_counter() - start
    print()

    return calculate_metrics(questions, rankings), elapsed


def evaluate_model(model_name):
    print(f"\n========== {model_name} ==========")

    engine = SemanticSearchIndex(model_name)
    print("Device:", engine.device)
    print("Chunks:", len(engine.chunks))
    print("FAISS vectors:", engine.index.ntotal)

    vector_rankings = []
    hybrid_rankings = []

    vector_start = time.perf_counter()

    for number, question in enumerate(questions, start=1):
        vector_rankings.append(
            engine.search(question["question"], top_k=TOP_K)
        )
        print(
            f"Vector search: {number}/{len(questions)}",
            end="\r",
        )

    vector_elapsed = time.perf_counter() - vector_start
    print()

    hybrid_start = time.perf_counter()

    for number, question in enumerate(questions, start=1):
        hybrid_rankings.append(
            hybrid_search(
                question["question"],
                semantic_index=engine,
                top_k=TOP_K,
                candidate_k=CANDIDATE_K,
                rrf_k=RRF_K,
            )
        )
        print(
            f"Hybrid search: {number}/{len(questions)}",
            end="\r",
        )

    hybrid_elapsed = time.perf_counter() - hybrid_start
    print()

    vector_metrics = calculate_metrics(questions, vector_rankings)
    hybrid_metrics = calculate_metrics(questions, hybrid_rankings)

    del engine
    gc.collect()

    if torch.backends.mps.is_available():
        torch.mps.empty_cache()

    return (
        vector_metrics,
        vector_elapsed,
        hybrid_metrics,
        hybrid_elapsed,
    )


def print_metrics(name, metrics, elapsed, selected_questions=None):
    details = metrics["details"]

    if selected_questions is not None:
        selected_ids = {item["id"] for item in selected_questions}
        details = [
            item for item in details if item["id"] in selected_ids
        ]

    count = len(details)
    recall = (
        sum(item["recall_at_5"] for item in details) / count
        if count else 0
    )
    mrr = (
        sum(item["reciprocal_rank"] for item in details) / count
        if count else 0
    )

    avg_time = elapsed / len(questions) if questions else 0

    print(
        f"{name:<24} "
        f"Recall@5: {recall:.4f} | "
        f"MRR: {mrr:.4f} | "
        f"Time: {elapsed:.2f}s | "
        f"Avg/query: {avg_time:.4f}s | "
        f"Questions: {count}"
    )


def main():
    results = {}
    timings = {}

    print("Total questions:", len(questions))
    print("English:", sum(q["language"] == "English" for q in questions))
    print("Roman Urdu:", sum(q["language"] == "Roman Urdu" for q in questions))
    print("Top K:", TOP_K)
    print("Candidate K:", CANDIDATE_K)
    print("RRF K:", RRF_K)

    results["BM25"], timings["BM25"] = evaluate_bm25()

    for label, model_name in [
        ("E5-small", E5_MODEL),
        ("Multilingual-MiniLM", MINILM_MODEL),
    ]:
        vector_metrics, vector_time, hybrid_metrics, hybrid_time = (
            evaluate_model(model_name)
        )

        results[label] = vector_metrics
        timings[label] = vector_time

        hybrid_label = f"BM25 + {label} RRF"
        results[hybrid_label] = hybrid_metrics
        timings[hybrid_label] = hybrid_time

    print("\n========== OVERALL RESULTS ==========")
    for name, metrics in results.items():
        print_metrics(name, metrics, timings[name])

    english_questions = [
        q for q in questions if q["language"] == "English"
    ]
    roman_questions = [
        q for q in questions if q["language"] == "Roman Urdu"
    ]

    print("\n========== ENGLISH RESULTS ==========")
    for name, metrics in results.items():
        print_metrics(name, metrics, timings[name], english_questions)

    print("\n========== ROMAN URDU RESULTS ==========")
    for name, metrics in results.items():
        print_metrics(name, metrics, timings[name], roman_questions)

    output = {
        "total_questions": len(questions),
        "top_k": TOP_K,
        "candidate_k": CANDIDATE_K,
        "rrf_k": RRF_K,
        "chunking_strategy": "heading",
        "timings_seconds": timings,
        "metrics": results,
    }

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        json.dump(output, file, indent=2, ensure_ascii=False)

    print("\nResults saved to:", OUTPUT_FILE.relative_to(PROJECT_ROOT))
    print("\nHYBRID EVALUATION: COMPLETED")


if __name__ == "__main__":
    main()
