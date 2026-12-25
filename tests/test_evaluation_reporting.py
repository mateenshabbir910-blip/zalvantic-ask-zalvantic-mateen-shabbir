import csv
import json

import pytest

import scripts.evaluate_week5 as evaluation


def sample_results():
    return [
        {
            "id": 1,
            "category": "english",
            "question": "What services does Zalvantic offer?",
            "answer": "- Build & Engineering [1]",
            "expected_answerable": True,
            "citation_valid": True,
            "expected_source_hit": True,
            "fact_phrase_coverage": 1.0,
            "matched_fact_count": 1,
            "expected_fact_count": 1,
            "fallback_returned": False,
            "policy_refusal": False,
            "preliminary_status": "PASS_CANDIDATE",
            "citation_valid_english": True,
            "citation_valid_roman_urdu": None,
            "validation_language": "english",
        },
        {
            "id": 11,
            "category": "roman_urdu",
            "question": "Zalvantic ki khidmatein kya hain?",
            "answer": "Zalvantic services deta hai. [1]",
            "expected_answerable": True,
            "citation_valid": True,
            "expected_source_hit": True,
            "fact_phrase_coverage": 1.0,
            "matched_fact_count": 5,
            "expected_fact_count": 5,
            "fallback_returned": False,
            "policy_refusal": False,
            "preliminary_status": "PASS_CANDIDATE",
            "citation_valid_english": False,
            "citation_valid_roman_urdu": True,
            "validation_language": "roman_urdu",
        },
    ]


def test_default_report_paths_match_documented_locations():
    json_report, csv_report = evaluation.resolve_report_paths()

    assert json_report == evaluation.ROOT / "reports/week5_evaluation.json"
    assert csv_report == evaluation.ROOT / "reports/week5_evaluation.csv"


def test_report_paths_apply_output_dir_and_suffix(tmp_path):
    json_report, csv_report = evaluation.resolve_report_paths(
        tmp_path,
        suffix="_20261123_2140",
    )

    assert json_report == tmp_path / "week5_evaluation_20261123_2140.json"
    assert csv_report == tmp_path / "week5_evaluation_20261123_2140.csv"


def test_existing_reports_are_not_overwritten_without_flag(tmp_path):
    json_report, csv_report = evaluation.resolve_report_paths(tmp_path)
    json_report.write_text("[]", encoding="utf-8")

    with pytest.raises(SystemExit) as error:
        evaluation.ensure_report_paths_available(json_report, csv_report)

    assert "Refusing to overwrite" in str(error.value)
    assert json_report.read_text(encoding="utf-8") == "[]"


def test_missing_reports_and_overwrite_flag_are_allowed(tmp_path):
    json_report, csv_report = evaluation.resolve_report_paths(tmp_path)

    evaluation.ensure_report_paths_available(json_report, csv_report)

    json_report.write_text("[]", encoding="utf-8")
    evaluation.ensure_report_paths_available(
        json_report,
        csv_report,
        overwrite=True,
    )


def test_save_reports_writes_json_and_csv(tmp_path):
    json_report, csv_report = evaluation.resolve_report_paths(
        tmp_path / "nested",
    )
    results = sample_results()

    evaluation.save_reports(results, json_report, csv_report)

    assert json.loads(json_report.read_text(encoding="utf-8")) == results

    with csv_report.open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    assert [row["id"] for row in rows] == ["1", "11"]
    assert set(evaluation.CSV_COLUMNS).issubset(set(rows[0].keys()))
    assert rows[1]["validation_language"] == "roman_urdu"
    assert rows[0]["citation_valid_english"] == "True"


def test_retrieve_chunks_defaults_to_hybrid_search(monkeypatch):
    calls = {}

    def fake_hybrid_search(question, index, top_k, candidate_k):
        calls["hybrid"] = (question, top_k, candidate_k)
        return [{"source": "company_overview.md", "text": "x"}]

    def fake_evidence_pack(*args, **kwargs):
        calls["pack"] = True
        return []

    monkeypatch.setattr(evaluation, "hybrid_search", fake_hybrid_search)
    monkeypatch.setattr(evaluation, "retrieve_evidence_pack", fake_evidence_pack)

    chunks = evaluation.retrieve_chunks("q", object())

    assert chunks == [{"source": "company_overview.md", "text": "x"}]
    assert calls["hybrid"] == ("q", 5, 20)
    assert "pack" not in calls


def test_retrieve_chunks_can_use_evidence_pack(monkeypatch):
    calls = {}

    def fake_hybrid_search(*args, **kwargs):
        calls["hybrid"] = True
        return []

    def fake_evidence_pack(question, index, top_k, candidate_k):
        calls["pack"] = (question, top_k, candidate_k)
        return [{"source": "custom_software.md", "text": "y"}]

    monkeypatch.setattr(evaluation, "hybrid_search", fake_hybrid_search)
    monkeypatch.setattr(evaluation, "retrieve_evidence_pack", fake_evidence_pack)

    chunks = evaluation.retrieve_chunks("q", object(), retrieval_mode="evidence-pack")

    assert chunks == [{"source": "custom_software.md", "text": "y"}]
    assert calls["pack"] == ("q", 5, 20)
    assert "hybrid" not in calls


def test_evaluate_question_dispatches_roman_urdu_validation(monkeypatch):
    captured = {}

    def fake_hybrid_search(question, index, top_k, candidate_k):
        return [{
            "source": "company_overview.md",
            "heading": "Zalvantic — Company Overview > Main Service Categories",
            "text": (
                "Build & Engineering, AI & Automation, Python Backend, "
                "Design & Brand, Strategy & Consulting"
            ),
        }]

    def fake_generate_answer(question, chunks, **kwargs):
        return (
            "Zalvantic Build & Engineering aur AI & Automation services "
            "deta hai. [1]"
        )

    def fake_validate_answer(answer, chunks, roman_urdu=False):
        captured["roman_urdu"] = roman_urdu
        return True

    monkeypatch.setattr(evaluation, "hybrid_search", fake_hybrid_search)
    monkeypatch.setattr(evaluation, "generate_answer", fake_generate_answer)
    monkeypatch.setattr(evaluation, "validate_answer", fake_validate_answer)

    english = evaluation.evaluate_question(
        {
            "id": 1,
            "category": "english",
            "question": "What services does Zalvantic offer?",
            "expected_answerable": True,
            "expected_sources": ["company_overview.md"],
            "expected_facts": ["Build & Engineering"],
        },
        object(),
    )

    assert captured["roman_urdu"] is False
    assert english["validation_language"] == "english"
    assert english["retrieval_mode"] == "hybrid"
    assert english["citation_valid"] is True
    assert english["citation_valid_roman_urdu"] is None

    roman = evaluation.evaluate_question(
        {
            "id": 11,
            "category": "roman_urdu",
            "question": "Zalvantic ki khidmatein kya hain?",
            "expected_answerable": True,
            "expected_sources": ["company_overview.md"],
            "expected_facts": ["Build & Engineering"],
        },
        object(),
    )

    assert captured["roman_urdu"] is True
    assert roman["validation_language"] == "roman_urdu"
    assert roman["citation_valid"] is True
    assert roman["citation_valid_roman_urdu"] is True


def test_fact_matcher_accepts_explicit_business_automation_wording():
    assert evaluation.fact_matches_answer(
        "data-entry automation",
        "- Data-entry and data-processing automation [2]",
    )


def test_fact_matcher_accepts_explicit_rest_graphql_wording():
    assert evaluation.fact_matches_answer(
        "REST and GraphQL APIs",
        "- REST and GraphQL API design [2]",
    )


@pytest.mark.parametrize(
    "fact,answer",
    [
        ("data-entry automation", "Data-processing automation"),
        ("data-entry automation", "Data-entry orchestration"),
        ("REST and GraphQL APIs", "REST API design"),
        ("REST and GraphQL APIs", "GraphQL API design"),
        ("REST and GraphQL APIs", "REST and SOAP APIs"),
    ],
)
def test_fact_matcher_rejects_unrelated_wording(fact, answer):
    assert not evaluation.fact_matches_answer(fact, answer)


def test_fact_matcher_is_case_insensitive_for_exact_wording():
    assert evaluation.fact_matches_answer(
        "data-entry automation",
        "DATA-ENTRY AUTOMATION",
    )


@pytest.mark.parametrize(
    "question_data,answer",
    [
        (
            {
                "id": 3,
                "category": "english",
                "question": (
                    "What business automation capabilities does "
                    "Zalvantic provide?"
                ),
                "expected_answerable": True,
                "expected_sources": ["ai_automation.md"],
                "expected_facts": [
                    "workflow automation",
                    "data-entry automation",
                    "CRM and ERP integration",
                    "custom scripts and bots",
                ],
            },
            "- Workflow automation and orchestration [2]\n"
            "- Data-entry and data-processing automation [2]\n"
            "- CRM and ERP integration [2]\n"
            "- Custom scripts and bots [2]",
        ),
        (
            {
                "id": 5,
                "category": "english",
                "question": (
                    "Which technologies and capabilities are included in "
                    "custom software development?"
                ),
                "expected_answerable": True,
                "expected_sources": ["custom_software.md"],
                "expected_facts": [
                    "full-stack web applications",
                    "REST and GraphQL APIs",
                    "database architecture",
                    "microservices",
                ],
            },
            "- Full-stack web applications [2]\n"
            "- REST and GraphQL API design [2]\n"
            "- Database architecture and optimization [2]\n"
            "- Microservices and cloud-native systems [2]",
        ),
    ],
)
def test_alias_wording_produces_full_coverage_and_pass(
    monkeypatch,
    question_data,
    answer,
):
    monkeypatch.setattr(
        evaluation,
        "retrieve_chunks",
        lambda *args, **kwargs: [
            {
                "source": question_data["expected_sources"][0],
                "heading": "test > Capabilities listed",
                "text": answer,
            }
        ],
    )
    monkeypatch.setattr(
        evaluation,
        "generate_answer",
        lambda *args, **kwargs: answer,
    )
    monkeypatch.setattr(
        evaluation,
        "validate_answer",
        lambda *args, **kwargs: True,
    )
    monkeypatch.setattr(
        evaluation,
        "validate_generated_answer",
        lambda *args, **kwargs: True,
    )
    monkeypatch.setattr(
        evaluation,
        "validate_roman_urdu_answer",
        lambda *args, **kwargs: True,
    )

    result = evaluation.evaluate_question(question_data, object())

    assert result["matched_fact_count"] == 4
    assert result["expected_fact_count"] == 4
    assert result["fact_phrase_coverage"] == 1.0
    assert result["preliminary_status"] == "PASS_CANDIDATE"
