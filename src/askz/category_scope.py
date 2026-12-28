"""Detect category-enumeration questions and derive their category set.

A company-level summary section can list every service category, while each
category document describes its own capabilities in child sections. A
question such as "describe all service categories and the capabilities under
each" names the *set* of categories but no single category, so the existing
name-based category matching cannot expand retrieval.

This module derives the category set from the summary list's own items. It
never hardcodes category names: an item is matched to a document title through
the same heading-alias helper the rest of the pipeline uses.
"""

import re

from askz.chunking import heading_name_aliases
from askz.search import tokenize

# "all/each/every/both" marks an enumeration rather than a single lookup.
ENUMERATION_PATTERN = re.compile(
    r"\b(?:all|each|every|both)\b",
    re.IGNORECASE,
)

# The question must be about categories, not a single named service.
CATEGORY_SET_PATTERN = re.compile(
    r"\bcategor(?:y|ies)\b",
    re.IGNORECASE,
)

# The question must also ask for capability/detail, not just category names.
CAPABILITY_DETAIL_PATTERN = re.compile(
    r"\b(?:capabilit(?:y|ies)|features?|services?|"
    r"offer(?:s|ed)?|provide[sd]?|include[sd]?|explain)\b",
    re.IGNORECASE,
)


def _heading_path(chunk):
    """Return a chunk's heading path for old and new chunk shapes."""
    if not isinstance(chunk, dict):
        return []

    heading_path = chunk.get("heading_path")

    if isinstance(heading_path, list):
        segments = [
            str(segment).strip()
            for segment in heading_path
            if str(segment).strip()
        ]

        if segments:
            return segments

    heading = str(chunk.get("heading", ""))
    return [segment.strip() for segment in heading.split(" > ") if segment.strip()]


def _alias_token_sets(text):
    return [
        frozenset(tokenize(alias))
        for alias in heading_name_aliases(text)
    ]


def is_category_enumeration_question(question):
    """Whether the question asks for every category and its capabilities.

    All three signals are required so that a plain category-list question
    ("what are the main service categories?") keeps its existing behaviour.
    """
    if not isinstance(question, str) or not question.strip():
        return False

    return bool(
        ENUMERATION_PATTERN.search(question)
        and CATEGORY_SET_PATTERN.search(question)
        and CAPABILITY_DETAIL_PATTERN.search(question)
    )


def category_prefixes_from_anchor(anchor, chunks):
    """Map an anchor list's items to one-segment document-title prefixes.

    ``anchor`` is expected to be a list chunk such as a company-overview
    category summary. Each item is matched to a document title by comparing
    normalised heading aliases. At least two distinct documents must match,
    otherwise this is not a multi-category enumeration and ``[]`` is returned.
    """
    if not isinstance(anchor, dict):
        return []

    items = anchor.get("items")

    if not isinstance(items, list):
        return []

    title_prefixes = []
    seen_prefixes = set()

    for chunk in chunks:
        path = _heading_path(chunk)

        if not path:
            continue

        prefix = (path[0],)

        if prefix in seen_prefixes:
            continue

        seen_prefixes.add(prefix)
        title_prefixes.append(prefix)

    matched = []
    seen_matched = set()

    for item in items:
        item_tokens = frozenset(tokenize(str(item)))

        if not item_tokens:
            continue

        for prefix in title_prefixes:
            if any(
                item_tokens == alias_tokens
                for alias_tokens in _alias_token_sets(prefix[0])
            ):
                if prefix not in seen_matched:
                    seen_matched.add(prefix)
                    matched.append(prefix)
                break

    if len(matched) < 2:
        return []

    return matched


def enumerated_category_prefixes(question, anchor, chunks):
    """Return the category prefixes when ``question`` enumerates categories."""
    if not is_category_enumeration_question(question):
        return []

    return category_prefixes_from_anchor(anchor, chunks)


def is_under_prefixes(chunk, prefixes):
    """Whether a chunk's heading path starts with one of the prefixes."""
    if not prefixes:
        return False

    path = tuple(_heading_path(chunk))

    return any(
        len(prefix) <= len(path) and path[:len(prefix)] == prefix
        for prefix in prefixes
    )
