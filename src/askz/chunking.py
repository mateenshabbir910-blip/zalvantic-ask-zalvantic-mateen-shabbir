import re

from askz.search import DATA_DIR

LIST_ITEM_PREFIX = re.compile(r"^(?:[-*•]+|\d+[.)])\s*")
HEADING_ALIAS_SEPARATOR = re.compile(r"\s+[—–]\s+|\s*:\s*")


def heading_name_aliases(heading):
    """Return a heading's full name and its shorter descriptive aliases.

    Some document titles combine a short category with a longer explanation,
    such as ``Build & Engineering — Custom Software and Web Development``.
    A question may name only the short category, so both forms are needed for
    structural matching. No category-specific names are hardcoded.
    """
    text = str(heading or "").strip()

    if not text:
        return []

    aliases = [text]

    for part in HEADING_ALIAS_SEPARATOR.split(text):
        part = part.strip()

        if part and part not in aliases:
            aliases.append(part)

    return aliases


def _is_capability_heading(heading_path):
    """Return True for capability/feature list subsections."""
    if not heading_path:
        return False

    return "capabilit" in heading_path[-1].strip().lower()


def chunk_by_heading(file_path):
    """Combine content under each Markdown heading into one chunk.

    Existing fields ``source``, ``heading`` and ``text`` keep their original
    meaning. Structural fields are added alongside them so retrieval can
    expand a parent section into its capability-list child without changing
    the public chunk contract.
    """
    lines = file_path.read_text(encoding="utf-8").splitlines()

    headings = []
    content = []
    items = []
    chunks = []
    chunk_ids_by_heading = {}
    used_chunk_ids = set()

    def make_chunk_id(heading_context):
        base = f"{file_path.name}::{heading_context}"
        candidate = base
        suffix = 2

        while candidate in used_chunk_ids:
            candidate = f"{base}#{suffix}"
            suffix += 1

        used_chunk_ids.add(candidate)
        return candidate

    def save_chunk():
        if content:
            heading_path = list(headings)
            heading_context = " > ".join(heading_path)

            # Ignore source metadata sections.
            if not (headings and headings[-1].strip().lower() == "source"):
                chunk_id = make_chunk_id(heading_context)

                parent_heading = (
                    " > ".join(heading_path[:-1])
                    if len(heading_path) > 1
                    else None
                )

                parent_id = (
                    chunk_ids_by_heading.get(parent_heading)
                    if parent_heading
                    else None
                )

                chunks.append({
                    "source": file_path.name,
                    "heading": heading_context,
                    "text": " ".join(content),
                    "chunk_id": chunk_id,
                    "parent_id": parent_id,
                    "heading_path": heading_path,
                    "level": len(heading_path),
                    "order": len(chunks),
                    "is_capability_list": _is_capability_heading(
                        heading_path
                    ),
                    # Original list entries, with Markdown numbering removed.
                    # ``text`` stays unchanged for retrieval compatibility.
                    "items": list(items),
                    "is_list": len(items) >= 2,
                })

                chunk_ids_by_heading[heading_context] = chunk_id

            content.clear()
            items.clear()

    for line in lines:
        stripped = line.strip()

        if not stripped:
            continue

        if stripped.startswith("#"):
            save_chunk()

            level = len(stripped) - len(stripped.lstrip("#"))
            heading = stripped.lstrip("#").strip()

            headings[:] = headings[:level - 1]
            headings.append(heading)
        else:
            cleaned = stripped.lstrip("- ").strip()
            content.append(cleaned)

            item = LIST_ITEM_PREFIX.sub("", stripped).strip()

            if item:
                items.append(item)

    save_chunk()

    return chunks


def load_heading_chunks():
    """Load heading-based chunks from all Markdown documents."""
    all_chunks = []

    for file_path in DATA_DIR.glob("*.md"):
        all_chunks.extend(chunk_by_heading(file_path))

    return all_chunks


def chunk_by_size(file_path, chunk_size=100, overlap=20):
    """Split a Markdown document into fixed-size word chunks per section."""
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be non-negative and smaller than chunk_size")

    lines = file_path.read_text(encoding="utf-8").splitlines()

    headings = []
    section_words = []
    chunks = []

    def save_section():
        if not section_words:
            return

        heading_context = " > ".join(headings)
        step = chunk_size - overlap

        for start in range(0, len(section_words), step):
            chunk_words = section_words[start:start + chunk_size]

            if not chunk_words:
                break

            chunks.append({
                "source": file_path.name,
                "heading": heading_context,
                "text": " ".join(chunk_words),
            })

            if start + chunk_size >= len(section_words):
                break

    for line in lines:
        stripped = line.strip()

        if not stripped:
            continue

        if stripped.startswith("#"):
            save_section()
            section_words.clear()

            level = len(stripped) - len(stripped.lstrip("#"))
            heading = stripped.lstrip("#").strip()

            headings[:] = headings[:level - 1]
            headings.append(heading)

        elif not (headings and headings[-1].strip().lower() == "source"):
            section_words.extend(stripped.lstrip("- ").strip().split())

    save_section()
    return chunks


def load_fixed_size_chunks(chunk_size=100, overlap=20):
    """Load fixed-size chunks from all Markdown documents."""
    all_chunks = []

    for file_path in DATA_DIR.glob("*.md"):
        all_chunks.extend(
            chunk_by_size(file_path, chunk_size, overlap)
        )

    return all_chunks
