from askz.chunking import load_heading_chunks
from askz.generation import (
    NO_INFORMATION_RESPONSE,
    is_claim_grounded,
    validate_answer,
    validate_generated_answer,
    validate_roman_urdu_answer,
)


def chunk_by_heading(suffix):
    chunks = load_heading_chunks()

    for chunk in chunks:
        if chunk["heading"].endswith(suffix):
            return chunk

    raise AssertionError(f"Missing chunk: {suffix}")


def fastapi_child():
    return chunk_by_heading("FastAPI Development > Capabilities listed")


def flask_child():
    return chunk_by_heading("Flask Development > Capabilities listed")


def main_categories():
    return chunk_by_heading("Main Service Categories")


def saas_child():
    return chunk_by_heading("SaaS Development > Capabilities listed")


def test_validator_rejects_unsupported_technical_terms():
    child = fastapi_child()
    claim = (
        "FastAPI application development includes asynchronous "
        "programming, Pydantic validation and serialization, JWT "
        "authentication and security practices, and REST APIs."
    )

    assert not validate_generated_answer(f"{claim} [1]", [child])
    assert not is_claim_grounded(claim, [child["text"]])


def test_validator_accepts_unsupported_term_when_correctly_cited():
    fastapi = fastapi_child()
    flask = flask_child()
    claim = (
        "FastAPI application development includes asynchronous "
        "programming, Pydantic validation and serialization, JWT "
        "authentication and security practices, and REST APIs."
    )

    assert validate_generated_answer(f"{claim} [1] [2]", [fastapi, flask])


def test_validator_accepts_framing_paraphrase():
    assert is_claim_grounded(
        "Zalvantic provides business automation.",
        ["Zalvantic offers business automation services."],
    )

    assert is_claim_grounded(
        "Zalvantic builds high-performance APIs with FastAPI.",
        ["Zalvantic describes building high-performance APIs with FastAPI."],
    )


def test_validator_rejects_unsupported_adjective():
    assert not is_claim_grounded(
        "Zalvantic provides free AI integration.",
        ["Zalvantic offers AI integration."],
    )


def test_section_heading_is_valid_supporting_evidence():
    chunk = {
        "source": "custom_software.md",
        "heading": "Custom Software Development > Capabilities listed",
        "text": "Full-stack web applications REST and GraphQL API design",
    }

    assert validate_generated_answer(
        "Custom software development includes full-stack web applications. [1]",
        [chunk],
    )


def test_ancestor_document_title_is_not_used_as_evidence():
    chunk = {
        "source": "custom_software.md",
        "heading": (
            "Build & Engineering — Custom Software and Web Development > "
            "Custom Software Development > Capabilities listed"
        ),
        "heading_path": [
            "Build & Engineering — Custom Software and Web Development",
            "Custom Software Development",
            "Capabilities listed",
        ],
        "text": "Full-stack web applications",
    }

    assert not validate_generated_answer("Engineering [1]", [chunk])


def test_generic_claim_still_requires_literal_support():
    assert is_claim_grounded(
        "Zalvantic offers services.",
        ["Zalvantic offers AI services."],
    )

    assert not is_claim_grounded(
        "Zalvantic offers services.",
        ["Python backend development."],
    )


def test_number_and_negation_checks_remain_strict():
    assert not is_claim_grounded(
        "Zalvantic has 500 employees.",
        ["Zalvantic has 50 employees."],
    )

    assert not is_claim_grounded(
        "Zalvantic does not offer AI integration.",
        ["Zalvantic offers AI integration."],
    )


def test_citation_bounds_remain_strict():
    chunk = {
        "source": "ai.md",
        "text": "Zalvantic provides AI automation services.",
    }

    assert not validate_generated_answer(
        "Zalvantic provides AI automation services. [2]",
        [chunk],
    )


def test_roman_urdu_accepts_canonical_english_terms():
    answer = (
        "Zalvantic Build & Engineering, AI & Automation, Python Backend, "
        "Design & Brand aur Strategy & Consulting services deta hai. [1]"
    )

    assert validate_roman_urdu_answer(answer, [main_categories()])


def test_roman_urdu_accepts_saas_technical_terms():
    answer = (
        "Zalvantic SaaS platform mein multi-tenant architecture aur "
        "role-based access control features deta hai. [1]"
    )

    assert validate_roman_urdu_answer(answer, [saas_child()])


def test_roman_urdu_rejects_unsupported_english_technical_term():
    answer = (
        "Zalvantic Kubernetes orchestration services deta hai. [1]"
    )

    assert not validate_roman_urdu_answer(answer, [main_categories()])


def test_roman_urdu_rejects_invented_number():
    answer = "Zalvantic 500 services deta hai. [1]"

    assert not validate_roman_urdu_answer(answer, [main_categories()])


def test_roman_urdu_rejects_negation_mismatch():
    chunk = {
        "source": "ai_automation.md",
        "heading": "AI & Automation > AI Integration",
        "text": "Zalvantic offers AI integration and business automation.",
    }

    assert not validate_roman_urdu_answer(
        "Zalvantic AI integration nahi deta. [1]",
        [chunk],
    )


def test_validate_answer_dispatches_to_matching_validator():
    categories = main_categories()
    roman_answer = (
        "Zalvantic Build & Engineering aur AI & Automation services "
        "deta hai. [1]"
    )

    assert validate_answer(roman_answer, [categories], roman_urdu=True)
    assert not validate_answer(roman_answer, [categories], roman_urdu=False)

    assert validate_answer(NO_INFORMATION_RESPONSE, [categories])
    assert validate_answer(
        NO_INFORMATION_RESPONSE,
        [categories],
        roman_urdu=True,
    )
