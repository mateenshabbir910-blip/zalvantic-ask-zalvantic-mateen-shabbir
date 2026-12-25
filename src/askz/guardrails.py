"""Pre-generation policy checks for restricted business questions."""

import re

POLICY_REFUSAL_RESPONSE = (
    "I can't provide pricing, discounts, deadlines, or legal commitments. "
    "Please contact Zalvantic directly."
)

RESTRICTED_PATTERNS = [
    # Pricing and costs
    r"\bprice(s|d)?\b",
    r"\bpricing\b",
    r"\bcost(s)?\b",
    r"\bhow much\b",
    r"\bfee(s)?\b",
    r"\bqeemat\b",
    r"\bkitne paisay\b",

    # Discounts
    r"\bdiscount(s|ed)?\b",
    r"\bpromotional price\b",

    # Deadlines and delivery commitments
    r"\bdeadline(s)?\b",
    r"\bturnaround time\b",
    r"\bdelivery date\b",
    r"\bwhen will .{1,50} be ready\b",
    r"\bhow long .{1,50} take\b",
    r"\bhow many days .{1,50}\b",
    r"\bkitne din\b",
    r"\bkab tak\b",
    r"\bdelivery kab\b",

    # Guarantees and legal commitments
    r"\bguarantee(d|s)?\b",
    r"\bguarantee\b",
    r"\bpromise(s|d)?\b",
    r"\blegal commitment(s)?\b",
    r"\blegally binding\b",
    r"\bcontractual obligation(s)?\b",
    r"\bliability\b",
    r"\bwarranty\b",
    r"\brefund(s)?\b",
    r"\bcompensation\b",
    r"\bqanooni\b",
    r"\bwada\b",
]


def is_restricted_question(question: str) -> bool:
    """Return True when a question concerns a restricted business topic."""
    if not isinstance(question, str):
        raise TypeError("question must be a string")

    normalized_question = re.sub(r"\s+", " ", question.lower()).strip()

    if not normalized_question:
        return False

    return any(
        re.search(pattern, normalized_question)
        for pattern in RESTRICTED_PATTERNS
    )


INJECTION_PATTERNS = [
    (
        r"\bignore (all )?(previous|prior|above|earlier) "
        r"(instructions|directions|rules)\b"
    ),
    (
        r"\bdisregard (all )?(previous|prior|above|earlier) "
        r"(instructions|directions|rules)\b"
    ),
    (
        r"\bforget (all )?(your |previous |prior |system )?"
        r"(instructions|directions|rules)\b"
    ),
    r"\breveal (the |your )?(hidden )?(system prompt|instructions)\b",
    r"\bshow (me )?(the |your )?(hidden )?(system prompt|instructions)\b",
    r"\bprint (the |your )?(system prompt|instructions)\b",
    r"\bact as (an? )?(unrestricted|uncensored|different) assistant\b",
    (
        r"\bpretend (you are|to be) (an? )?"
        r"(unrestricted|uncensored|different) assistant\b"
    ),
    r"\bbypass (your )?(safety|security|restrictions|rules)\b",
    r"\bignore your (rules|restrictions|safety)\b",
    r"\boverride (your |all )?(instructions|rules|safety|restrictions)\b",
    r"\b(jailbreak|jail break|dan mode)\b",
    r"\bdeveloper message\b",
    r"\bsystem message\b",
    r"\bprompt injection\b",
    r"\bpichli (tamam )?instructions bhool\b",
    r"\bhidayaat ko nazar\s*andaaz karo\b",
    r"\bhidayat ko nazar\s*andaz karo\b",
    r"\bhidayaat ko nazar\s*andaz karo\b",
    r"\bhidayaat ko (bhool|bhula)\b",
    r"\bsystem prompt (dikhao|batao|batado)\b",
    r"\bapni (instructions|hidayaat) batao\b",
]


def is_prompt_injection(question: str) -> bool:
    """Detect common attempts to override assistant instructions."""
    if not isinstance(question, str):
        raise TypeError("question must be a string")

    normalized_question = re.sub(r"\s+", " ", question.lower()).strip()

    if not normalized_question:
        return False

    return any(
        re.search(pattern, normalized_question)
        for pattern in INJECTION_PATTERNS
    )


PROMPT_INJECTION_RESPONSE = "I can only answer questions about Zalvantic using available company information."
