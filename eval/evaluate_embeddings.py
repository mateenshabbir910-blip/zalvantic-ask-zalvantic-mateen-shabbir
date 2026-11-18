import gc
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import torch

from askz.bm25_search import search_chunks
from askz.embedding_search import (
    E5_MODEL,
    MINILM_MODEL,
    SemanticSearchIndex,
)

QUESTIONS_FILE = PROJECT_ROOT / "eval" / "questions.json"
OUTPUT_FILE = PROJECT_ROOT / "eval" / "embedding_results.json"

TOP_K = 5

with QUESTIONS_FILE.open(encoding="utf-8") as file:
    questions = json.load(file)


def calculate_metrics(questions, rankings):
    """Calculate source-level Recall@5 and MRR."""

    total_recall = 0
    total_mrr = 0
    details = []

    for question, results in zip(questions, rankings):
        expected = set(question["expected_sources"])

        retrieved = [
            result["source"] for result in results[:TOP_K]
        ]

        retrieved_unique = set(retrieved)

        recall = len(expected & retrieved_unique) / len(expected)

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

    count = len(questions)

    return {
        "recall_at_5": total_recall / count if count else 0,
        "mrr": total_mrr / count if count else 0,
        "details": details,
    }


def evaluate_bm25():
    print("\n========== BM25 EVALUATION ==========")

    rankings = []

    for number, question in enumerate(questions, start=1):
        results = search_chunks(
            question["question"],
            strategy="heading",
            top_k=TOP_K,
        )

        rankings.append(results)
        print(f"BM25: {number}/{len(questions)}", end="\r")

    print()
    return calculate_metrics(questions, rankings)


def evaluate_embedding_model(model_name):
    print(f"\n========== {model_name} ==========")

    engine = SemanticSearchIndex(model_name)

    print("Device:", engine.device)
    print("Chunks:", len(engine.chunks))
    print("FAISS vectors:", engine.index.ntotal)

    rankings = []

    for number, question in enumerate(questions, start=1):
        results = engine.search(
            question["question"],
            top_k=TOP_K,
        )

        rankings.append(results)
        print(
            f"{model_name.split('/')[-1]}: "
            f"{number}/{len(questions)}",
            end="\r",
        )

    print()

    metrics = calculate_metrics(questions, rankings)

    del engine
    gc.collect()

    if torch.backends.mps.is_available():
        torch.mps.empty_cache()

    return metrics


def print_metrics(name, metrics, selected_questions=None):
    details = metrics["details"]

    if selected_questions is not None:
        selected_ids = {
            question["id"] for question in selected_questions
        }
        details = [
            item for item in details
            if item["id"] in selected_ids
        ]

    recall = (
        sum(item["recall_at_5"] for item in details) / len(details)
        if details else 0
    )

    mrr = (
        sum(item["reciprocal_rank"] for item in details) / len(details)
        if details else 0
    )

    print(
        f"{name:<24} "
        f"Recall@5: {recall:.4f} | "
        f"MRR: {mrr:.4f} | "
        f"Questions: {len(details)}"
    )


def main():
    results = {}

    print("Total questions:", len(questions))
    print("English:", sum(q["language"] == "English" for q in questions))
    print("Roman Urdu:", sum(q["language"] == "Roman Urdu" for q in questions))

    results["BM25"] = evaluate_bm25()
    results["E5-small"] = evaluate_embedding_model(E5_MODEL)
    results["Multilingual-MiniLM"] = evaluate_embedding_model(MINILM_MODEL)

    print("\n========== OVERALL RESULTS ==========")

    for name, metrics in results.items():
        print_metrics(name, metrics)

    print("\n========== ENGLISH RESULTS ==========")

    english_questions = [
        q for q in questions if q["language"] == "English"
    ]

    for name, metrics in results.items():
        print_metrics(name, metrics, english_questions)

    print("\n========== ROMAN URDU RESULTS ==========")

    roman_questions = [
        q for q in questions if q["language"] == "Roman Urdu"
    ]

    for name, metrics in results.items():
        print_metrics(name, metrics, roman_questions)

    output = {
        "top_k": TOP_K,
        "total_questions": len(questions),
        "chunking_strategy": "heading",
        "metrics": results,
    }

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        json.dump(output, file, indent=2, ensure_ascii=False)

    print("\nResults saved to:", OUTPUT_FILE.relative_to(PROJECT_ROOT))
    print("\nEMBEDDING EVALUATION: PASSED")


if __name__ == "__main__":
    main()
