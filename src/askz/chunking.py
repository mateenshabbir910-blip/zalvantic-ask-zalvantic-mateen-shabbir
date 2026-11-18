from pathlib import Path

from askz.search import DATA_DIR


def chunk_by_heading(file_path):
    """Combine content under each Markdown heading into one chunk."""
    lines = file_path.read_text(encoding="utf-8").splitlines()

    headings = []
    content = []
    chunks = []

    def save_chunk():
        if content:
            heading_context = " > ".join(headings)

            # Ignore source metadata sections.
            if not (headings and headings[-1].strip().lower() == "source"):
                chunks.append({
                    "source": file_path.name,
                    "heading": heading_context,
                    "text": " ".join(content)
                })

            content.clear()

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
            content.append(stripped.lstrip("- ").strip())

    save_chunk()

    return chunks


def load_heading_chunks():
    """Load heading-based chunks from all Markdown documents."""
    all_chunks = []

    for file_path in DATA_DIR.glob("*.md"):
        all_chunks.extend(chunk_by_heading(file_path))

    return all_chunks


def chunk_by_size(file_path, chunk_size=100, overlap=20):
    """Split a Markdown document into fixed-size word chunks."""
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be non-negative and smaller than chunk_size")

    lines = file_path.read_text(encoding="utf-8").splitlines()

    headings = []
    content = []

    for line in lines:
        stripped = line.strip()

        if not stripped:
            continue

        if stripped.startswith("#"):
            level = len(stripped) - len(stripped.lstrip("#"))
            heading = stripped.lstrip("#").strip()

            headings[:] = headings[:level - 1]
            headings.append(heading)
        elif not (headings and headings[-1].strip().lower() == "source"):
            content.append(stripped.lstrip("- ").strip())

    words = " ".join(content).split()
    chunks = []

    step = chunk_size - overlap

    for start in range(0, len(words), step):
        chunk_words = words[start:start + chunk_size]

        if not chunk_words:
            break

        chunks.append({
            "source": file_path.name,
            "heading": " > ".join(headings),
            "text": " ".join(chunk_words)
        })

        # Stop when the remaining words are already covered.
        if start + chunk_size >= len(words):
            break

    return chunks


def load_fixed_size_chunks(chunk_size=100, overlap=20):
    """Load fixed-size chunks from all Markdown documents."""
    all_chunks = []

    for file_path in DATA_DIR.glob("*.md"):
        all_chunks.extend(
            chunk_by_size(file_path, chunk_size, overlap)
        )

    return all_chunks
