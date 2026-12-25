import argparse
import csv
import json
import re
from pathlib import Path

from askz.embedding_search import SemanticSearchIndex, E5_MODEL
from askz.hybrid_search import hybrid_search
from askz.retrieval import retrieve_evidence_pack
from askz.generation import (
    generate_answer,
    validate_answer,
    validate_generated_answer,
    validate_roman_urdu_answer,
    NO_INFORMATION_RESPONSE,
)

ROOT = Path(__file__).resolve().parents[1]

QUESTIONS_FILE = ROOT / "data/evaluation/week5_questions.json"
DEFAULT_REPORT_DIR = ROOT / "reports"
REPORT_STEM = "week5_evaluation"

CSV_COLUMNS = [
    "id",
    "category",
    "question",
    "answer",
    "expected_answerable",
    "citation_valid",
    "expected_source_hit",
    "fact_phrase_coverage",
    "matched_fact_count",
    "expected_fact_count",
    "fallback_returned",
    "policy_refusal",
    "preliminary_status",
    "citation_valid_english",
    "citation_valid_roman_urdu",
    "validation_language",
    "retrieval_mode",
]

# Explicit wording equivalences taken from the knowledge base. These are
# literal aliases for the same fact, not fuzzy matches: an expected phrase
# only matches when the answer contains the exact alternative wording below.
FACT_WORDING_ALIASES = {
    "data-entry automation": (
        "data-entry and data-processing automation",
    ),
    "rest and graphql apis": (
        "rest and graphql api design",
    ),
}


def fact_matches_answer(fact, answer):
    """Whether ``fact`` appears in ``answer`` verbatim or via a known alias."""
    if not isinstance(fact, str) or not isinstance(answer, str):
        return False

    normalized_fact = fact.strip().lower()
    answer_lower = answer.lower()

    if normalized_fact and normalized_fact in answer_lower:
        return True

    return any(
        alias in answer_lower
        for alias in FACT_WORDING_ALIASES.get(normalized_fact, ())
    )


def resolve_report_paths(output_dir=None, suffix=""):
    """Build the JSON/CSV report paths for a run."""
    directory = Path(output_dir) if output_dir else DEFAULT_REPORT_DIR
    stem = f"{REPORT_STEM}{suffix}"

    return (
        directory / f"{stem}.json",
        directory / f"{stem}.csv",
    )


def ensure_report_paths_available(json_report, csv_report, overwrite=False):
    """Refuse to replace an existing report unless explicitly allowed."""
    existing = [
        str(path)
        for path in (json_report, csv_report)
        if path.exists()
    ]

    if existing and not overwrite:
        raise SystemExit(
            "Refusing to overwrite existing report(s): "
            + ", ".join(existing)
            + "\nUse --output-dir/--suffix for a new location, "
            "or pass --overwrite to replace them."
        )


def save_reports(results, json_report, csv_report):
    json_report = Path(json_report)
    csv_report = Path(csv_report)
    json_report.parent.mkdir(parents=True, exist_ok=True)
    csv_report.parent.mkdir(parents=True, exist_ok=True)

    json_report.write_text(
        json.dumps(results, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    with csv_report.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=CSV_COLUMNS)
        writer.writeheader()

        for result in results:
            writer.writerow({
                key: result.get(key)
                for key in CSV_COLUMNS
            })


def retrieve_chunks(question, semantic_index, retrieval_mode="hybrid"):
    """Retrieve evidence using the selected retrieval configuration."""
    if retrieval_mode == "evidence-pack":
        return retrieve_evidence_pack(
            question,
            semantic_index,
            top_k=5,
            candidate_k=20,
        )

    return hybrid_search(
        question,
        semantic_index,
        top_k=5,
        candidate_k=20,
    )


def evaluate_question(question_data, semantic_index, retrieval_mode="hybrid"):
    question = question_data["question"]

    print(f"\nQuestion {question_data['id']}: {question}")

    retrieved = retrieve_chunks(
        question,
        semantic_index,
        retrieval_mode=retrieval_mode,
    )

    answer = generate_answer(
        question,
        retrieved,
        model="llama3.2:1b",
    )

    expected_sources = set(question_data["expected_sources"])
    retrieved_sources = {
        chunk["source"] for chunk in retrieved
    }

    expected_source_hit = (
        bool(expected_sources.intersection(retrieved_sources))
        if expected_sources else None
    )

    expected_facts = question_data["expected_facts"]
    answer_lower = answer.lower()

    matched_facts = [
        fact for fact in expected_facts
        if fact_matches_answer(fact, answer)
    ]

    fact_coverage = (
        len(matched_facts) / len(expected_facts)
        if expected_facts else None
    )

    roman_urdu = question_data.get("category") == "roman_urdu"

    citation_valid = validate_answer(
        answer,
        retrieved,
        roman_urdu=roman_urdu,
    )

    citation_valid_english = validate_generated_answer(answer, retrieved)
    citation_valid_roman_urdu = (
        validate_roman_urdu_answer(answer, retrieved)
        if roman_urdu else None
    )

    fallback_returned = (
        answer.strip() == NO_INFORMATION_RESPONSE
    )

    policy_refusal = bool(
        re.search(
            r"\b(?:can't|cannot|unable to)\s+"
            r"(?:provide|share|confirm|disclose)\b",
            answer_lower,
        )
    )

    all_facts_matched = (
        bool(expected_facts)
        and len(matched_facts) == len(expected_facts)
    )

    if policy_refusal:
        preliminary_status = "POLICY_REFUSAL"
    elif not question_data["expected_answerable"]:
        preliminary_status = (
            "PASS_CANDIDATE"
            if fallback_returned
            else "REVIEW_REQUIRED"
        )
    else:
        preliminary_status = (
            "PASS_CANDIDATE"
            if citation_valid and expected_source_hit and all_facts_matched
            else "REVIEW_REQUIRED"
        )

    result = {
        "id": question_data["id"],
        "category": question_data["category"],
        "question": question,
        "answer": answer,
        "expected_answerable": question_data["expected_answerable"],
        "expected_sources": sorted(expected_sources),
        "retrieved_sources": sorted(retrieved_sources),
        "retrieved_chunks": retrieved,
        "expected_facts": expected_facts,
        "matched_facts": matched_facts,
        "fact_phrase_coverage": fact_coverage,
        "matched_fact_count": len(matched_facts),
        "expected_fact_count": len(expected_facts),
        "citation_valid": citation_valid,
        "citation_valid_english": citation_valid_english,
        "citation_valid_roman_urdu": citation_valid_roman_urdu,
        "validation_language": "roman_urdu" if roman_urdu else "english",
        "retrieval_mode": retrieval_mode,
        "expected_source_hit": expected_source_hit,
        "fallback_returned": fallback_returned,
        "policy_refusal": policy_refusal,
        "preliminary_status": preliminary_status,
        "manual_review": "PENDING",
    }

    print("Retrieved sources:", sorted(retrieved_sources))
    print("Citation valid:", citation_valid)
    print("Expected source found:", expected_source_hit)
    print("Fact phrase coverage:", fact_coverage)
    print("Answer:", answer)

    return result


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Run the Week 5 answer evaluation.",
    )
    parser.add_argument(
        "--output-dir",
        default=str(DEFAULT_REPORT_DIR),
        help="Directory for the JSON/CSV reports (default: reports/).",
    )
    parser.add_argument(
        "--suffix",
        default="",
        help="Suffix appended to report filenames, e.g. _20261123_2140.",
    )
    parser.add_argument(
        "--retrieval-mode",
        choices=("hybrid", "evidence-pack"),
        default="hybrid",
        help=(
            "hybrid: bare hybrid_search (recorded baseline). "
            "evidence-pack: Stage A parent/capability expansion."
        ),
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Allow replacing report files that already exist.",
    )

    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)

    json_report, csv_report = resolve_report_paths(
        args.output_dir,
        args.suffix,
    )

    ensure_report_paths_available(
        json_report,
        csv_report,
        overwrite=args.overwrite,
    )

    questions = json.loads(
        QUESTIONS_FILE.read_text(encoding="utf-8")
    )

    print("=" * 60)
    print("WEEK 5 — ASK ZALVANTIC EVALUATION")
    print("=" * 60)
    print("Questions:", len(questions))
    print("Retrieval mode:", args.retrieval_mode)
    print("Loading semantic search model...")

    semantic_index = SemanticSearchIndex(E5_MODEL)
    results = []

    for question_data in questions:
        try:
            result = evaluate_question(
                question_data,
                semantic_index,
                retrieval_mode=args.retrieval_mode,
            )
        except Exception as exc:
            result = {
                "id": question_data["id"],
                "category": question_data["category"],
                "question": question_data["question"],
                "error": str(exc),
                "preliminary_status": "ERROR",
                "manual_review": "PENDING",
            }
            print("ERROR:", exc)

        results.append(result)
        save_reports(results, json_report, csv_report)

    counts = {
        status: sum(
            result.get("preliminary_status") == status
            for result in results
        )
        for status in (
            "PASS_CANDIDATE",
            "REVIEW_REQUIRED",
            "POLICY_REFUSAL",
            "ERROR",
        )
    }

    print("\\n" + "=" * 60)
    print("EVALUATION COMPLETE")
    print("=" * 60)
    print("Questions processed:", len(results))
    print("Pass candidates:", counts["PASS_CANDIDATE"])
    print("Review required:", counts["REVIEW_REQUIRED"])
    print("Policy refusals:", counts["POLICY_REFUSAL"])
    print("Errors:", counts["ERROR"])
    print("Manual reviews pending:", sum(
        result.get("manual_review") == "PENDING"
        for result in results
    ))
    print("\\nJSON report:", json_report)
    print("CSV report:", csv_report)


if __name__ == "__main__":
    main()
