"""Adapter that wires the existing Week 1-6 RAG pipeline into the API.

This module does not reimplement retrieval, generation, guardrails, validation,
Roman Urdu handling, or evidence packing. It only orchestrates the existing
functions and exposes a small result object for the HTTP layer.
"""

import json
import threading
import urllib.request
from dataclasses import dataclass, field

from askz.generation import (
    CITATION_PATTERN,
    NO_INFORMATION_RESPONSE,
    _citation_numbers_for_order,
    _is_roman_urdu_question,
    _valid_evidence_chunks,
    generate_answer,
    order_context_for_question,
)
from askz.guardrails import (
    POLICY_REFUSAL_RESPONSE,
    PROMPT_INJECTION_RESPONSE,
    is_prompt_injection,
    is_restricted_question,
)
from askz.greetings import greeting_response
from askz.retrieval import retrieve_evidence_pack

STATUS_ANSWERED = "answered"
STATUS_POLICY_REFUSAL = "policy_refusal"
STATUS_INJECTION_REFUSAL = "prompt_injection_refusal"
STATUS_INSUFFICIENT_EVIDENCE = "insufficient_evidence"
STATUS_GENERATION_ERROR = "generation_error"


@dataclass(frozen=True)
class Citation:
    ref: int
    heading: str
    source: str


@dataclass(frozen=True)
class PipelineResult:
    answer: str
    answer_status: str
    language: str
    citations: list[Citation] = field(default_factory=list)
    retrieved_chunks: int = 0


def classify_answer(answer):
    """Map a final pipeline answer to a stable analytics status."""
    if not answer:
        return STATUS_GENERATION_ERROR

    if answer == POLICY_REFUSAL_RESPONSE:
        return STATUS_POLICY_REFUSAL

    if answer == PROMPT_INJECTION_RESPONSE:
        return STATUS_INJECTION_REFUSAL

    if answer == NO_INFORMATION_RESPONSE:
        return STATUS_INSUFFICIENT_EVIDENCE

    return STATUS_ANSWERED


def detect_language(question):
    return "roman_urdu" if _is_roman_urdu_question(question) else "english"


def extract_citations(answer, chunks, question):
    """Resolve citation numbers in the answer to their source chunks."""
    if not answer or not chunks:
        return []

    valid_chunks = _valid_evidence_chunks(chunks)

    if not valid_chunks:
        return []

    ordered = order_context_for_question(question, valid_chunks)
    numbers = _citation_numbers_for_order(ordered, valid_chunks)
    by_number = {}

    for index, chunk in enumerate(ordered):
        number = numbers[index] if index < len(numbers) else index + 1
        by_number[number] = chunk

    refs = sorted({int(value) for value in CITATION_PATTERN.findall(answer)})
    citations = []

    for ref in refs:
        chunk = by_number.get(ref)

        if not chunk:
            continue

        citations.append(
            Citation(
                ref=ref,
                heading=str(chunk.get("heading", "")),
                source=str(chunk.get("source", "")),
            )
        )

    return citations


def check_ollama_model(settings):
    """Return True when the configured model is advertised by Ollama."""
    url = settings.ollama_url.rstrip("/") + "/api/tags"

    try:
        request = urllib.request.Request(url, method="GET")

        with urllib.request.urlopen(
            request,
            timeout=settings.model_check_timeout,
        ) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except Exception:
        return False

    available = {
        str(model.get("name", ""))
        for model in payload.get("models", [])
        if isinstance(model, dict)
    }

    model = settings.model

    return any(
        name == model
        or name.split(":")[0] == model
        or name.startswith(model + ":")
        for name in available
    )


class RAGPipeline:
    """Lazy, thread-safe wrapper around the existing RAG components."""

    def __init__(self, settings):
        self.settings = settings
        self._index = None
        self._ready = False
        self._error = None
        self._lock = threading.Lock()

    @property
    def ready(self):
        return self._ready

    @property
    def error(self):
        return self._error

    def ensure_ready(self):
        if self._ready:
            return self._index

        with self._lock:
            if self._ready:
                return self._index

            try:
                # Imported lazily so API unit tests do not load torch.
                from askz.embedding_search import SemanticSearchIndex

                self._index = SemanticSearchIndex(
                    self.settings.embedding_model,
                )
                self._ready = True
                self._error = None
            except Exception as exc:  # pragma: no cover - environment specific
                self._error = f"{type(exc).__name__}: {exc}"
                raise

        return self._index

    def answer(self, question):
        language = detect_language(question)

        if is_restricted_question(question):
            return PipelineResult(
                answer=POLICY_REFUSAL_RESPONSE,
                answer_status=STATUS_POLICY_REFUSAL,
                language=language,
            )

        if is_prompt_injection(question):
            return PipelineResult(
                answer=PROMPT_INJECTION_RESPONSE,
                answer_status=STATUS_INJECTION_REFUSAL,
                language=language,
            )

        greeting = greeting_response(question)

        if greeting is not None:
            return PipelineResult(
                answer=greeting,
                answer_status=STATUS_ANSWERED,
                language=language,
            )

        index = self.ensure_ready()
        chunks = retrieve_evidence_pack(
            question,
            index,
            top_k=self.settings.top_k,
            candidate_k=self.settings.candidate_k,
            rrf_k=self.settings.rrf_k,
        )

        answer = generate_answer(
            question,
            chunks,
            model=self.settings.model,
            timeout=self.settings.generation_timeout,
            base_url=self.settings.ollama_url,
        )
        status = classify_answer(answer)

        citations = (
            extract_citations(answer, chunks, question)
            if status == STATUS_ANSWERED
            else []
        )

        return PipelineResult(
            answer=answer,
            answer_status=status,
            language=language,
            citations=citations,
            retrieved_chunks=len(chunks),
        )
