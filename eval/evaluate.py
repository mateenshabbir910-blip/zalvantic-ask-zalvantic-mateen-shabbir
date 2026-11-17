import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from askz.search import search_knowledge_base


EVALUATION_FILE = PROJECT_ROOT / "eval" / "questions.json"
TOP_K = 5


def load_questions():
    with EVALUATION_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)


def evaluate():
    questions = load_questions()

    total_questions = len(questions)
    successful_questions = 0
    failures = []

    for item in questions:
        question = item["question"]
        expected_sources = set(item["expected_sources"])

        results = search_knowledge_base(question, top_k=TOP_K)

        retrieved_sources = {
            result["source"] for result in results
        }

        if expected_sources.intersection(retrieved_sources):
            successful_questions += 1
        else:
            failures.append({
                "id": item["id"],
                "question": question,
                "expected_sources": sorted(expected_sources),
                "retrieved_sources": sorted(retrieved_sources)
            })

    recall_at_5 = successful_questions / total_questions if total_questions else 0

    print("\n===================================")
    print("      SEARCH EVALUATION REPORT")
    print("===================================")
    print(f"Total questions: {total_questions}")
    print(f"Successful questions: {successful_questions}")
    print(f"Failed questions: {len(failures)}")
    print(f"Recall@{TOP_K}: {recall_at_5:.2%}")

    if failures:
        print("\nQuestions needing improvement:")
        for failure in failures:
            print(f"\nID: {failure['id']}")
            print(f"Question: {failure['question']}")
            print(f"Expected: {failure['expected_sources']}")
            print(f"Retrieved: {failure['retrieved_sources']}")


if __name__ == "__main__":
    evaluate()
