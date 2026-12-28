"""Section-aware evidence assembly on top of hybrid retrieval.

The existing ``hybrid_search`` pipeline is left unchanged so the recorded
retrieval benchmark remains comparable. This module adds a controlled
parent-child expansion step:

1. Run the existing hybrid retrieval.
2. For each selected parent section, include its capability-list child.
3. If the question names a category, include every capability list under it.
4. If a capability-list child is selected directly, include its parent
   introduction when capacity allows.
5. Deduplicate and enforce a hard context budget.

Expansion is deliberately narrow: only capability/feature lists are pulled
in. Arbitrary siblings are never added.
"""

from askz.category_scope import (
    enumerated_category_prefixes,
    is_under_prefixes,
)
from askz.chunking import heading_name_aliases, load_heading_chunks
from askz.hybrid_search import hybrid_search
from askz.roman_urdu import normalize_roman_urdu
from askz.search import tokenize

# Context budget: at most this many chunks and characters reach generation.
DEFAULT_MAX_CONTEXT_CHUNKS = 8
DEFAULT_MAX_CONTEXT_CHARS = 6000

# Structural heading segments describe document layout, not a named category.
# Without this guard, a question containing "capabilities" makes every
# "Capabilities listed" section look explicitly named and floods the context.
GENERIC_HEADING_SEGMENTS = {
    "overview",
    "introduction",
    "summary",
    "capabilities",
    "capabilities listed",
    "features",
    "features listed",
    "source",
    "sources",
}


def _legacy_key(chunk):
    """Fallback identity for chunks that predate structural metadata."""
    return (
        chunk.get("source"),
        chunk.get("heading"),
        chunk.get("text"),
    )


def _build_lookup(chunks):
    """Index chunks by structural id and by legacy identity."""
    by_id = {}
    by_legacy = {}

    for chunk in chunks:
        chunk_id = chunk.get("chunk_id")

        if chunk_id:
            by_id[chunk_id] = chunk

        by_legacy[_legacy_key(chunk)] = chunk

    return by_id, by_legacy


def _resolve(chunk, by_id, by_legacy):
    """Return the metadata-rich version of a retrieved chunk when available."""
    chunk_id = chunk.get("chunk_id")

    if chunk_id and chunk_id in by_id:
        return by_id[chunk_id]

    return by_legacy.get(_legacy_key(chunk), chunk)


def _section_matches_question(question, chunk):
    """Check whether a selected section name relates to the question.

    Only the section's own heading segment is compared. Parent document
    names such as ``Design & Brand`` therefore do not make every sibling
    look relevant.
    """
    if not question:
        return True

    heading_path = chunk.get("heading_path")

    if not heading_path:
        heading = chunk.get("heading", "")
        heading_path = heading.split(" > ") if heading else []

    if not heading_path:
        return True

    question_tokens = set(tokenize(normalize_roman_urdu(question)))
    section_tokens = set(tokenize(heading_path[-1]))

    return bool(question_tokens.intersection(section_tokens))


def _heading_path(chunk):
    """Return a normalised heading path for old and new chunk shapes."""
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


def _heading_alias_tokens(segment):
    """Return token sets for a heading and its shorter aliases."""
    return [
        set(tokenize(alias))
        for alias in heading_name_aliases(segment)
    ]


def _segment_names_question(segment, question_tokens):
    """Whether a heading segment is explicitly named by the question."""
    return any(
        len(tokens) >= 2 and tokens.issubset(question_tokens)
        for tokens in _heading_alias_tokens(segment)
    )


def _is_generic_heading_segment(segment):
    """Whether a heading segment is structural rather than a category name."""
    normalized = " ".join(str(segment).lower().split())

    return (
        normalized in GENERIC_HEADING_SEGMENTS
        or normalized.startswith("capabilit")
    )


def _named_category_prefixes(question, chunks):
    """Return heading-path prefixes that the question names as a category.

    A question can name a short category while the document title carries a
    longer description. Matching heading aliases makes both forms equivalent
    without hardcoding any category names.
    """
    if not question:
        return []

    question_tokens = set(tokenize(normalize_roman_urdu(question)))

    if not question_tokens:
        return []

    prefixes = []
    seen = set()

    for chunk in chunks:
        path = _heading_path(chunk)

        for depth in range(len(path), 0, -1):
            if _is_generic_heading_segment(path[depth - 1]):
                continue

            if not _segment_names_question(path[depth - 1], question_tokens):
                continue

            prefix = tuple(path[:depth])

            if prefix not in seen:
                seen.add(prefix)
                prefixes.append(prefix)

            break

    return prefixes


def _is_under_prefixes(chunk, prefixes):
    """Whether a chunk's heading path starts with one of the prefixes."""
    path = tuple(_heading_path(chunk))

    return any(
        len(prefix) <= len(path) and path[:len(prefix)] == prefix
        for prefix in prefixes
    )


def _capability_children(chunks):
    """Map parent chunk id to its capability-list children, in order."""
    children = {}

    for chunk in chunks:
        if not chunk.get("is_capability_list"):
            continue

        parent_id = chunk.get("parent_id")

        if parent_id:
            children.setdefault(parent_id, []).append(chunk)

    for siblings in children.values():
        siblings.sort(key=lambda item: item.get("order", 0))

    return children


def build_evidence_pack(
    results,
    chunks=None,
    question=None,
    max_chunks=None,
    max_chars=DEFAULT_MAX_CONTEXT_CHARS,
    include_parent_when_child=True,
):
    """Expand retrieved sections with their capability-list children.

    ``results`` is an ordered list from ``hybrid_search``. The returned list
    preserves that order and inserts each capability child immediately after
    its parent. When ``question`` is supplied, only sections whose own name
    relates to the question are expanded, plus every capability list under a
    category the question names. The result is bounded by ``max_chunks`` and
    ``max_chars``.

    A question that enumerates categories ("all ... categories and their
    capabilities") names no single category. For that shape the category set
    is derived from the ranked summary list, and the chunk ceiling is raised
    to fit those categories. ``max_chars`` remains a hard cap. An explicit
    ``max_chunks`` is always respected.
    """
    if not results:
        return []

    if max_chunks is None:
        max_chunks = DEFAULT_MAX_CONTEXT_CHUNKS
        allow_enumeration_expansion = True
    else:
        allow_enumeration_expansion = False

    if max_chunks <= 0 or max_chars <= 0:
        return []

    if chunks is None:
        chunks = load_heading_chunks()

    by_id, by_legacy = _build_lookup(chunks)
    children = _capability_children(chunks)
    category_prefixes = (
        _named_category_prefixes(question, chunks)
        if question
        else []
    )

    selected = []
    selected_ids = set()
    selected_legacy = set()
    total_chars = 0

    def add(chunk, reason=None):
        nonlocal total_chars

        if not chunk:
            return None

        resolved = _resolve(chunk, by_id, by_legacy)
        chunk_id = resolved.get("chunk_id")
        legacy = _legacy_key(resolved)

        if chunk_id and chunk_id in selected_ids:
            return None

        if not chunk_id and legacy in selected_legacy:
            return None

        text = resolved.get("text", "")

        if not isinstance(text, str) or not text.strip():
            return None

        text_length = len(text.strip())

        if selected and total_chars + text_length > max_chars:
            return None

        item = dict(resolved)

        if reason:
            item["expanded"] = True
            item["expansion_reason"] = reason

        selected.append(item)

        if chunk_id:
            selected_ids.add(chunk_id)
        else:
            selected_legacy.add(legacy)

        total_chars += text_length
        return item

    def is_category_capability(chunk):
        return (
            bool(chunk.get("is_capability_list"))
            and _is_under_prefixes(chunk, category_prefixes)
        )

    def discard(item):
        nonlocal total_chars

        for index, candidate in enumerate(selected):
            if candidate is item:
                break
        else:
            return

        selected.pop(index)
        removed_id = item.get("chunk_id")

        if removed_id:
            selected_ids.discard(removed_id)
        else:
            selected_legacy.discard(_legacy_key(item))

        total_chars -= len(item.get("text", "").strip())

    def prune_for_category(required):
        while selected and len(selected) + required > max_chunks:
            removable = [
                index
                for index, item in enumerate(selected)
                if not _is_under_prefixes(item, category_prefixes)
            ]

            if not removable:
                removable = [
                    index
                    for index, item in enumerate(selected)
                    if not is_category_capability(item)
                ]

            if not removable:
                break

            discard(selected[removable[-1]])

    for result in results:
        if len(selected) >= max_chunks:
            break

        parent = add(result)

        if parent is None:
            continue

        parent_id = parent.get("chunk_id")

        if not parent_id:
            continue

        if not _section_matches_question(question, parent):
            continue

        for child in children.get(parent_id, []):
            if len(selected) >= max_chunks:
                break

            add(child, reason=f"capability_child_of:{parent_id}")

    # A question that enumerates categories names the set, not any single
    # category. Derive the set from the ranked summary list and include every
    # section under those categories. This is the only case where the chunk
    # ceiling is raised; ``max_chars`` stays a hard cap.
    enumerated_prefixes = []
    enumeration_anchor_id = None

    if question and allow_enumeration_expansion:
        for result in results:
            resolved = _resolve(result, by_id, by_legacy)
            prefixes = enumerated_category_prefixes(
                question,
                resolved,
                chunks,
            )

            if prefixes:
                enumerated_prefixes = prefixes
                enumeration_anchor_id = resolved.get("chunk_id")
                break

    if enumerated_prefixes:
        for item in list(selected):
            if item.get("chunk_id") == enumeration_anchor_id:
                continue

            if not is_under_prefixes(item, enumerated_prefixes):
                discard(item)

        category_chunks = [
            chunk
            for chunk in chunks
            if isinstance(chunk, dict)
            and is_under_prefixes(chunk, enumerated_prefixes)
        ]
        category_chunks.sort(key=lambda item: item.get("order", 0))

        selected_now = {
            item.get("chunk_id")
            for item in selected
            if item.get("chunk_id")
        }
        missing = [
            chunk
            for chunk in category_chunks
            if chunk.get("chunk_id") not in selected_now
        ]

        max_chunks = max(max_chunks, len(selected) + len(missing))

        for chunk in missing:
            add(chunk, reason="enumerated_category_chunk")

        category_prefixes = list(category_prefixes) + [
            prefix
            for prefix in enumerated_prefixes
            if prefix not in category_prefixes
        ]

    # When the question names a category, every capability list under that
    # category answers it, even if only one list reached the top-k cutoff.
    # Make room by dropping unrelated chunks first, then category intros.
    for prefix in category_prefixes:
        category_lists = [
            chunk
            for chunk in chunks
            if isinstance(chunk, dict)
            and chunk.get("is_capability_list")
            and tuple(_heading_path(chunk))[:len(prefix)] == prefix
        ]
        category_lists.sort(key=lambda item: item.get("order", 0))
        missing = [
            chunk
            for chunk in category_lists
            if chunk.get("chunk_id") not in selected_ids
        ]

        if not missing:
            continue

        prune_for_category(len(missing))

        for chunk in missing:
            add(
                chunk,
                reason=(
                    "category_capability_list_of:"
                    + " > ".join(prefix)
                ),
            )

    # Include the parent introduction when a capability child was selected
    # directly and its parent did not already fit in the ranking. A
    # question-relevant parent is guaranteed a slot; unrelated parents are
    # only added when capacity remains.
    if include_parent_when_child:
        for item in list(selected):
            if not item.get("is_capability_list"):
                continue

            parent_id = item.get("parent_id")

            if not parent_id or parent_id in selected_ids:
                continue

            parent = by_id.get(parent_id)

            if parent is None:
                continue

            if len(selected) >= max_chunks:
                if not _section_matches_question(question, parent):
                    continue

                removable = [
                    index
                    for index, candidate in enumerate(selected)
                    if candidate is not item
                    and candidate.get("chunk_id") != parent_id
                    and not _section_matches_question(
                        question,
                        candidate,
                    )
                ]

                if not removable:
                    continue

                discard(selected[removable[-1]])

            add(
                parent,
                reason=f"parent_of_capability_child:{parent_id}",
            )

    return selected


def retrieve_evidence_pack(
    question,
    semantic_index,
    top_k=5,
    candidate_k=20,
    rrf_k=60,
    max_chunks=None,
    max_chars=DEFAULT_MAX_CONTEXT_CHARS,
    include_parent_when_child=True,
):
    """Run hybrid retrieval, then expand parent sections with capability lists."""
    results = hybrid_search(
        question,
        semantic_index,
        top_k=top_k,
        candidate_k=candidate_k,
        rrf_k=rrf_k,
    )

    return build_evidence_pack(
        results,
        question=question,
        max_chunks=max_chunks,
        max_chars=max_chars,
        include_parent_when_child=include_parent_when_child,
    )
