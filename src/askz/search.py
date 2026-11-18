from pathlib import Path
import re

# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Knowledge Base location
DATA_DIR = PROJECT_ROOT / "data" / "raw"

STOPWORDS = {
    "is", "the", "a", "an", "and", "or", "to",
    "of", "in", "for", "does", "do", "what",
    "which", "how", "can", "with", "by", "on",
    "are", "does", "zalvantic",
    "ki", "konsi", "hain"
}


def tokenize(text):
    """Convert text into normalized lowercase searchable words."""
    words = re.findall(r"[a-zA-Z0-9]+", text.lower())

    normalized_words = []

    for word in words:
        # Remove stopwords before normalization.
        if word in STOPWORDS or word == "when":
            continue

        # Normalize related word forms.
        if word.endswith("ies") and len(word) > 4:
            word = word[:-3] + "y"
        elif word == "developing":
            word = "development"
        elif (
            word.endswith("s")
            and not word.endswith(("ss", "us", "is"))
            and len(word) > 3
        ):
            word = word[:-1]

        normalized_words.append(word)

    return normalized_words


def extract_passages(file_path):
    """Extract paragraphs with their Markdown heading context."""
    lines = file_path.read_text(encoding="utf-8").splitlines()

    headings = []
    paragraph = []
    passages = []

    def save_paragraph():
        if paragraph:
            body = " ".join(paragraph)
            heading_context = " > ".join(headings)

            # Skip source metadata; it is not useful search content.
            if not (headings and headings[-1].strip().lower() == "source"):
                passages.append({
                    "source": file_path.name,
                    "heading": heading_context,
                    "text": body
                })

            paragraph.clear()

    for line in lines:
        stripped = line.strip()

        if not stripped:
            save_paragraph()
            continue

        if stripped.startswith("#"):
            save_paragraph()

            level = len(stripped) - len(stripped.lstrip("#"))
            heading = stripped.lstrip("#").strip()

            headings[:] = headings[:level - 1]
            headings.append(heading)
        else:
            paragraph.append(stripped.lstrip("- ").strip())

    save_paragraph()
    return passages


def search_knowledge_base(question, top_k=5):
    """Find passages that share keywords with the question."""
    query_words = set(tokenize(question))

    if not query_words:
        return []

    all_passages = []

    for file_path in DATA_DIR.glob("*.md"):
        all_passages.extend(extract_passages(file_path))

    results = []

    for passage in all_passages:
        searchable_text = (
            passage["heading"] + " " + passage["text"]
        )

        document_words = set(tokenize(searchable_text))
        matched_words = query_words.intersection(document_words)

        if matched_words:
            score = len(matched_words) / len(query_words)

            results.append({
                **passage,
                "score": score,
                "matched_words": sorted(matched_words)
            })

    results.sort(key=lambda item: item["score"], reverse=True)

    return results[:top_k]


def main():
    print("\n===================================")
    print("       ZALVANTIC KNOWLEDGE SEARCH")
    print("===================================")

    if not DATA_DIR.exists():
        print("Knowledge Base folder not found.")
        return

    if not list(DATA_DIR.glob("*.md")):
        print("No Markdown files found in data/raw.")
        return

    question = input("\nEnter your question: ").strip()

    if not question:
        print("Please enter a question.")
        return

    results = search_knowledge_base(question)

    print("\nSearch Results")
    print("-----------------------------------")

    if not results:
        print("No relevant information found.")
        return

    for index, result in enumerate(results, start=1):
        print(f"\nResult {index}")
        print(f"Section: {result['heading']}")
        print(f"Source: {result['source']}")
        print(f"Relevance Score: {result['score']:.2f}")
        print(f"Matched Words: {', '.join(result['matched_words'])}")
        print(f"Information: {result['text']}")

    print("\n-----------------------------------")


if __name__ == "__main__":
    main()
