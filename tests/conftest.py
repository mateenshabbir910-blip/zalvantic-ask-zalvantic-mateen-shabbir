"""Shared fixtures for Week 7 API tests.

Heavy components (the embedding index, Ollama, and the real analytics file) are
replaced with fakes so the unit suite never needs a running model server.
"""

import json

import pytest
from fastapi.testclient import TestClient

from askz.api.config import Settings
from askz.api.main import create_app
from askz.api.pipeline import Citation, PipelineResult


class FakePipeline:
    """Deterministic stand-in for RAGPipeline."""

    def __init__(
        self,
        answer="Zalvantic offers AI integration and business automation [1].",
        answer_status="answered",
        language="english",
        citations=None,
        error=None,
        ready=True,
    ):
        self.answer_text = answer
        self.answer_status = answer_status
        self.language = language
        self.citations = (
            citations
            if citations is not None
            else [Citation(ref=1, heading="Main Service Categories", source="company_overview.md")]
        )
        self.error = error
        self.ready = ready
        self.calls = []

    def ensure_ready(self):
        return None

    def answer(self, question):
        self.calls.append(question)

        if self.error:
            raise self.error

        return PipelineResult(
            answer=self.answer_text,
            answer_status=self.answer_status,
            language=self.language,
            citations=self.citations,
            retrieved_chunks=1,
        )


def parse_sse(text):
    """Parse an SSE response body into ``(event, data)`` tuples."""
    events = []

    for block in text.replace("\r\n", "\n").split("\n\n"):
        if not block.strip():
            continue

        event = "message"
        data_lines = []

        for line in block.split("\n"):
            if line.startswith("event:"):
                event = line[6:].strip()
            elif line.startswith("data:"):
                data_lines.append(line[5:].lstrip())

        if data_lines:
            events.append((event, json.loads("\n".join(data_lines))))

    return events


@pytest.fixture
def make_settings(tmp_path):
    def _make(**overrides):
        values = {
            "database_path": str(tmp_path / "askz_analytics.sqlite"),
            "rate_limit_enabled": False,
            "model_check_timeout": 0.05,
            "cors_origins": (
                "http://example.test",
                "http://127.0.0.1:8000",
            ),
        }
        values.update(overrides)
        return Settings(**values)

    return _make


@pytest.fixture
def build_app(make_settings):
    def _build(
        pipeline=None,
        store=None,
        model_checker=True,
        **overrides,
    ):
        settings = make_settings(**overrides)

        if callable(model_checker):
            checker = model_checker
        else:
            def checker():
                return bool(model_checker)

        return create_app(
            settings=settings,
            pipeline=pipeline if pipeline is not None else FakePipeline(),
            store=store,
            model_checker=checker,
        )

    return _build


@pytest.fixture
def client(build_app):
    app = build_app()

    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def parse_events():
    return parse_sse
