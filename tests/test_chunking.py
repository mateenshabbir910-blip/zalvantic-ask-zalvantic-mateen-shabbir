from askz.chunking import chunk_by_heading, chunk_by_size


def test_chunk_by_heading_preserves_heading_context(tmp_path):
    file_path = tmp_path / "sample.md"

    file_path.write_text(
        "# Python Backend\n\n"
        "## FastAPI Development\n\n"
        "FastAPI builds APIs.\n\n"
        "FastAPI supports async programming.\n\n"
        "## Django Development\n\n"
        "Django builds web applications.\n",
        encoding="utf-8",
    )

    chunks = chunk_by_heading(file_path)

    assert len(chunks) == 2

    assert chunks[0]["heading"] == (
        "Python Backend > FastAPI Development"
    )

    assert "FastAPI builds APIs." in chunks[0]["text"]
    assert "FastAPI supports async programming." in chunks[0]["text"]

    assert chunks[1]["heading"] == (
        "Python Backend > Django Development"
    )


def test_chunk_by_heading_preserves_nested_heading_context(tmp_path):
    file_path = tmp_path / "sample.md"

    file_path.write_text(
        "# Python Backend\n\n"
        "## FastAPI Development\n\n"
        "### Capabilities\n\n"
        "JWT authentication.\n",
        encoding="utf-8",
    )

    chunks = chunk_by_heading(file_path)

    assert len(chunks) == 1

    assert chunks[0]["heading"] == (
        "Python Backend > FastAPI Development > Capabilities"
    )


def test_chunk_by_heading_skips_source_metadata(tmp_path):
    file_path = tmp_path / "sample.md"

    file_path.write_text(
        "# Python Backend\n\n"
        "FastAPI development.\n\n"
        "## Source\n\n"
        "https://example.com\n",
        encoding="utf-8",
    )

    chunks = chunk_by_heading(file_path)

    assert len(chunks) == 1
    assert chunks[0]["text"] == "FastAPI development."


def test_chunk_by_heading_records_bullet_items_without_changing_text(tmp_path):
    file_path = tmp_path / "sample.md"

    file_path.write_text(
        "# Python Backend\n"
        "## FastAPI Development\n"
        "### Capabilities listed\n"
        "- Asynchronous programming\n"
        "- Pydantic validation\n",
        encoding="utf-8",
    )

    chunks = chunk_by_heading(file_path)

    assert chunks[0]["text"] == (
        "Asynchronous programming Pydantic validation"
    )
    assert chunks[0]["items"] == [
        "Asynchronous programming",
        "Pydantic validation",
    ]
    assert chunks[0]["is_list"] is True


def test_chunk_by_heading_records_numbered_service_categories(tmp_path):
    file_path = tmp_path / "sample.md"

    file_path.write_text(
        "# Company Overview\n"
        "## Main Service Categories\n"
        "1. Build & Engineering\n"
        "2. AI & Automation\n"
        "3. Design & Brand\n",
        encoding="utf-8",
    )

    chunks = chunk_by_heading(file_path)

    assert chunks[0]["items"] == [
        "Build & Engineering",
        "AI & Automation",
        "Design & Brand",
    ]
    assert chunks[0]["is_list"] is True


def test_fixed_size_chunking_respects_chunk_size(tmp_path):
    file_path = tmp_path / "sample.md"
    file_path.write_text(" ".join(f"word{i}" for i in range(95)), encoding="utf-8")

    chunks = chunk_by_size(file_path, chunk_size=40, overlap=10)

    assert len(chunks) == 3
    assert len(chunks[0]["text"].split()) == 40
    assert len(chunks[1]["text"].split()) == 40
    assert len(chunks[2]["text"].split()) == 35


def test_fixed_size_chunking_preserves_overlap(tmp_path):
    file_path = tmp_path / "sample.md"
    file_path.write_text(" ".join(f"word{i}" for i in range(95)), encoding="utf-8")

    chunks = chunk_by_size(file_path, chunk_size=40, overlap=10)

    assert chunks[0]["text"].split()[-10:] == chunks[1]["text"].split()[:10]
    assert chunks[1]["text"].split()[-10:] == chunks[2]["text"].split()[:10]


def test_fixed_size_chunking_rejects_invalid_parameters(tmp_path):
    file_path = tmp_path / "sample.md"
    file_path.write_text("Some sample content.", encoding="utf-8")

    import pytest

    with pytest.raises(ValueError):
        chunk_by_size(file_path, chunk_size=0, overlap=0)

    with pytest.raises(ValueError):
        chunk_by_size(file_path, chunk_size=40, overlap=40)


def test_fixed_size_chunking_preserves_each_section_heading(tmp_path):
    file_path = tmp_path / "sample.md"
    file_path.write_text(
        "# Python Backend\n"
        "## FastAPI\n"
        "FastAPI builds APIs and supports async programming.\n"
        "## Django\n"
        "Django builds secure web applications for businesses.\n",
        encoding="utf-8",
    )

    chunks = chunk_by_size(file_path, chunk_size=3, overlap=1)

    fastapi_chunks = [
        chunk for chunk in chunks if "FastAPI" in chunk["text"]
    ]
    django_chunks = [
        chunk for chunk in chunks if "Django" in chunk["text"]
    ]

    assert fastapi_chunks
    assert django_chunks

    assert all(
        chunk["heading"] == "Python Backend > FastAPI"
        for chunk in fastapi_chunks
    )
    assert all(
        chunk["heading"] == "Python Backend > Django"
        for chunk in django_chunks
    )
