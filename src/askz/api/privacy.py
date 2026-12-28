"""Privacy helpers for the anonymised question log.

The analytics database stores a sanitised question, never raw personal data.
Email addresses, phone-like numbers, long digit runs, and common credential
patterns are redacted before insertion.
"""

import re
import unicodedata

EMAIL_PATTERN = re.compile(
    r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
)

# Phone-like runs: at least seven digits, optionally separated by spaces,
# dots, dashes, or parentheses. This intentionally also catches long numeric
# identifiers, which are not needed for question analytics.
PHONE_PATTERN = re.compile(
    r"(?<!\w)(?:\+?\(?\d[\d\s().-]{5,}\d)(?!\w)"
)

LONG_DIGITS_PATTERN = re.compile(r"\b\d{7,}\b")

SECRET_PATTERN = re.compile(
    r"\b(?:sk-[A-Za-z0-9_-]{8,}|"
    r"ghp_[A-Za-z0-9]{8,}|"
    r"AKIA[0-9A-Z]{8,})\b"
)

BEARER_PATTERN = re.compile(
    r"\bBearer\s+[A-Za-z0-9._~+/-]{8,}=*",
    re.IGNORECASE,
)

CONTROL_PATTERN = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")

EMAIL_PLACEHOLDER = "[redacted-email]"
PHONE_PLACEHOLDER = "[redacted-phone]"
SECRET_PLACEHOLDER = "[redacted-secret]"


def sanitize_question(question, max_chars=2000):
    """Return a log-safe version of a user question.

    The function is deterministic and only removes/rewrites recognised
    sensitive patterns. It does not store any request metadata.
    """
    if not isinstance(question, str):
        raise TypeError("question must be a string")

    text = unicodedata.normalize("NFKC", question)
    text = CONTROL_PATTERN.sub(" ", text)
    text = EMAIL_PATTERN.sub(EMAIL_PLACEHOLDER, text)
    text = SECRET_PATTERN.sub(SECRET_PLACEHOLDER, text)
    text = BEARER_PATTERN.sub(SECRET_PLACEHOLDER, text)

    def _redact_phone(match):
        digits = re.sub(r"\D", "", match.group(0))

        if len(digits) >= 7:
            return PHONE_PLACEHOLDER

        return match.group(0)

    text = PHONE_PATTERN.sub(_redact_phone, text)
    text = LONG_DIGITS_PATTERN.sub(PHONE_PLACEHOLDER, text)
    text = re.sub(r"\s+", " ", text).strip()

    if max_chars and len(text) > max_chars:
        text = text[:max_chars].rstrip() + "..."

    return text


def detect_language(question):
    """Return ``english`` or ``roman_urdu`` using the existing detector."""
    from askz.generation import _is_roman_urdu_question

    return "roman_urdu" if _is_roman_urdu_question(question) else "english"
