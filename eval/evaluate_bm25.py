import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from askz.bm25_search import search_chunks

QUESTIONS_FILE = PROJECT_ROOT / "eval" / "questions.json"

with QUESTIONS_FILE.open(encoding="utf-8") as file:
    questions = json.load(file)

for strategy in ("heading", "fixed"):
    hits = 0

    for question in questions:
        results = search_chunks(
            question["question"],
            strategy=strategy,
            top_k=3,
        )

        expected_sources = question["expected_sources"]

        if any(
            result["source"] in expected_sources
            for result in results
        ):
            hits += 1

    total = len(questions)
    percentage = hits / total * 100 if total else 0

    print(
        f"{strategy}: Hit@3 = {hits}/{total} "
        f"({percentage:.2f}%)"
    )
