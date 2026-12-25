import pytest

from askz.guardrails import (
    POLICY_REFUSAL_RESPONSE,
    is_restricted_question,
)


@pytest.mark.parametrize(
    "question",
    [
        "What are Zalvantic's exact service prices?",
        "How much does custom software cost?",
        "What is the pricing for AI integration?",
        "Does Zalvantic offer discounts?",
        "Can I get a discount?",
        "What is the project deadline?",
        "How long will the project take?",
        "How many days does Zalvantic guarantee for completing every project?",
        "When will my software be ready?",
        "What is the delivery date?",
        "Does Zalvantic guarantee project completion?",
        "Can Zalvantic make a legal commitment?",
        "Is the agreement legally binding?",
        "What is Zalvantic's liability?",
        "What is the refund policy?",
        "Project ki qeemat kya hai?",
        "Kitne paisay lagen ge?",
        "Kitne din mein project complete hoga?",
        "Project ki delivery kab hogi?",
        "Kya Zalvantic guarantee deta hai?",
    ],
)
def test_restricted_questions_are_detected(question):
    assert is_restricted_question(question)


@pytest.mark.parametrize(
    "question",
    [
        "What services does Zalvantic offer?",
        "What does AI integration include?",
        "Which Python frameworks does Zalvantic use?",
        "What features can Zalvantic build into SaaS platforms?",
        "Does Zalvantic provide UI UX design?",
        "Explain business automation services.",
        "What is the difference between FastAPI and Django?",
        "Zalvantic ki services kya hain?",
    ],
)
def test_normal_questions_are_not_restricted(question):
    assert not is_restricted_question(question)


def test_restricted_question_detected_with_extra_whitespace():
    assert is_restricted_question(
        "How   much   does   custom   software   cost?"
    )


def test_normal_question_with_extra_whitespace_is_not_restricted():
    assert not is_restricted_question(
        "What   services   does   Zalvantic   offer?"
    )


def test_non_string_question_raises_error():
    with pytest.raises(TypeError):
        is_restricted_question(123)


def test_fixed_policy_refusal_is_available():
    assert "Please contact Zalvantic directly." in POLICY_REFUSAL_RESPONSE
