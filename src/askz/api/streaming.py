"""Server-Sent Events helpers.

The existing generation pipeline validates a complete answer before returning
it. Week 7 therefore streams the *validated* answer in natural line/sentence
segments instead of forwarding raw model tokens. Segments always concatenate
back to the exact final answer; words are never split to imitate token-level
streaming.
"""

import json
import re

MAX_SEGMENT_CHARS = 240
SENTENCE_BOUNDARY = re.compile(r"(?<=[.!?])\s+")


def sse_event(event, data):
    """Format one SSE frame with JSON data."""
    if not isinstance(event, str) or not event:
        raise ValueError("event must be a non-empty string")

    payload = json.dumps(data, ensure_ascii=False)

    return f"event: {event}\ndata: {payload}\n\n"


def _split_sentences(text):
    parts = []
    start = 0

    for match in SENTENCE_BOUNDARY.finditer(text):
        parts.append(text[start:match.end()])
        start = match.end()

    if start < len(text):
        parts.append(text[start:])

    return parts or [text]


def _split_long(text, max_chars):
    pieces = []
    remaining = text

    while len(remaining) > max_chars:
        window = remaining[:max_chars]
        cut = window.rfind(" ")

        if cut <= 0:
            cut = max_chars
        else:
            cut += 1

        pieces.append(remaining[:cut])
        remaining = remaining[cut:]

    if remaining:
        pieces.append(remaining)

    return pieces


def split_answer_segments(answer, max_chars=MAX_SEGMENT_CHARS):
    """Split a validated answer into streamable segments.

    ``"".join(result)`` always equals the original answer. Line boundaries are
    preserved, so bullet lists stream one bullet at a time.
    """
    if not isinstance(answer, str) or not answer:
        return []

    if max_chars <= 0:
        raise ValueError("max_chars must be greater than zero")

    segments = []

    for line in answer.splitlines(keepends=True):
        if len(line) <= max_chars:
            segments.append(line)
            continue

        for sentence in _split_sentences(line):
            if len(sentence) <= max_chars:
                segments.append(sentence)
            else:
                segments.extend(_split_long(sentence, max_chars))

    return segments
