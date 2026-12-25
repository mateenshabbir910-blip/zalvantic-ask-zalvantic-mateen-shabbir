"""Deterministic replies for standalone conversational greetings.

Greetings are not company questions, so they bypass retrieval and generation.
Detection is deliberately strict: the whole message must be a greeting with
optional surrounding punctuation. A message that merely starts with a greeting
is not matched and continues through the normal RAG pipeline.
"""

import re

HELLO_RESPONSE = "Hello! Welcome to Ask Zalvantic. How can I help you?"
HI_RESPONSE = "Hi! How can I assist you with Zalvantic's services?"
SALAM_RESPONSE = "Wa Alaikum Assalam! How can I help you?"
GOOD_MORNING_RESPONSE = "Good morning! Welcome to Ask Zalvantic."
GOOD_AFTERNOON_RESPONSE = "Good afternoon! Welcome to Ask Zalvantic."
GOOD_EVENING_RESPONSE = "Good evening! Welcome to Ask Zalvantic."

_ENGLISH_GREETINGS = {
    "hello": HELLO_RESPONSE,
    "hi": HI_RESPONSE,
    "hey": HELLO_RESPONSE,
    "good morning": GOOD_MORNING_RESPONSE,
    "good afternoon": GOOD_AFTERNOON_RESPONSE,
    "good evening": GOOD_EVENING_RESPONSE,
}

# Roman Urdu / Urdu greetings, compared after removing spaces and separators.
_SALAM_GREETINGS = {
    "assalamoalaikum",
    "assalamualaikum",
    "assalamualikum",
    "assalamualaykum",
    "salam",
    "aoa",
}

_EDGE_PUNCTUATION = "!?.,;:'\"()[]{}<>-_/\\|"


def _normalize(text):
    return re.sub(r"\s+", " ", text.strip().lower())


def greeting_response(question):
    """Return a deterministic greeting reply, or ``None`` for a real question.

    Only a message that is entirely a greeting (plus optional punctuation)
    matches. This keeps questions such as "Hello, how does Zalvantic help
    businesses?" on the existing RAG path.
    """
    if not isinstance(question, str):
        return None

    normalized = _normalize(question)

    if not normalized:
        return None

    normalized = normalized.strip(_EDGE_PUNCTUATION).strip()

    if normalized in _ENGLISH_GREETINGS:
        return _ENGLISH_GREETINGS[normalized]

    squashed = re.sub(r"[\s\-_]+", "", normalized)

    if squashed in _SALAM_GREETINGS:
        return SALAM_RESPONSE

    return None
