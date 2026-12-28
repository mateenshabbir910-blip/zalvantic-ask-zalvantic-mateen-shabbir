"""Pydantic request/response models for the Week 7 API."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

MAX_REQUEST_QUESTION_CHARS = 8000


class ChatRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    question: str = Field(
        ...,
        min_length=1,
        max_length=MAX_REQUEST_QUESTION_CHARS,
        description="Question about Zalvantic in English or Roman Urdu.",
    )

    @field_validator("question")
    @classmethod
    def question_must_not_be_blank(cls, value):
        stripped = value.strip()

        if not stripped:
            raise ValueError("question must not be empty")

        return stripped


class HealthResponse(BaseModel):
    status: Literal["ok", "degraded"]
    service: str
    version: str
    database: str
    rag_pipeline: str
    model: str
