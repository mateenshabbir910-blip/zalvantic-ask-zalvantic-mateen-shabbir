"""Week 7 API configuration.

All settings are read from environment variables so the same code runs in
development, tests, and a future deployment without editing source files.
No secret values are hardcoded.
"""

import os
from dataclasses import dataclass, field
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]

DEFAULT_EMBEDDING_MODEL = "intfloat/multilingual-e5-small"
DEFAULT_CORS_ORIGINS = (
    "http://127.0.0.1:8000",
    "http://localhost:8000",
    "http://127.0.0.1:5500",
    "http://localhost:5500",
    "null",
)


def _env_bool(name, default):
    raw = os.getenv(name)

    if raw is None:
        return default

    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _env_int(name, default):
    raw = os.getenv(name)

    if raw is None or not raw.strip():
        return default

    try:
        return int(raw)
    except ValueError as exc:
        raise ValueError(f"{name} must be an integer") from exc


def _env_float(name, default):
    raw = os.getenv(name)

    if raw is None or not raw.strip():
        return default

    try:
        return float(raw)
    except ValueError as exc:
        raise ValueError(f"{name} must be a number") from exc


def _env_list(name, default):
    raw = os.getenv(name)

    if raw is None:
        return default

    values = tuple(
        value.strip()
        for value in raw.split(",")
        if value.strip()
    )

    return values or default


@dataclass(frozen=True)
class Settings:
    """Runtime configuration for the Ask Zalvantic HTTP service."""

    service_name: str = "ask-zalvantic"
    service_version: str = "0.8.0"
    model: str = "llama3.2:1b"
    ollama_url: str = "http://localhost:11434"
    embedding_model: str = DEFAULT_EMBEDDING_MODEL
    generation_timeout: int = 120
    model_check_timeout: float = 1.5

    top_k: int = 5
    candidate_k: int = 20
    rrf_k: int = 60

    database_path: str = str(PROJECT_ROOT / "data" / "askz_analytics.db")
    unanswered_page_size: int = 200

    chat_rate_limit: str = "10/minute"
    rate_limit_enabled: bool = True

    cors_origins: tuple[str, ...] = field(default_factory=lambda: DEFAULT_CORS_ORIGINS)
    cors_allow_private_network: bool = True
    admin_token: str | None = None
    max_question_chars: int = 2000
    widget_dir: str = str(PROJECT_ROOT / "widget")

    @classmethod
    def from_env(cls):
        return cls(
            model=os.getenv("ASKZ_OLLAMA_MODEL", cls.model),
            ollama_url=os.getenv("ASKZ_OLLAMA_URL", cls.ollama_url),
            embedding_model=os.getenv(
                "ASKZ_EMBEDDING_MODEL",
                DEFAULT_EMBEDDING_MODEL,
            ),
            generation_timeout=_env_int(
                "ASKZ_GENERATION_TIMEOUT",
                cls.generation_timeout,
            ),
            model_check_timeout=_env_float(
                "ASKZ_MODEL_CHECK_TIMEOUT",
                cls.model_check_timeout,
            ),
            top_k=_env_int("ASKZ_TOP_K", cls.top_k),
            candidate_k=_env_int("ASKZ_CANDIDATE_K", cls.candidate_k),
            rrf_k=_env_int("ASKZ_RRF_K", cls.rrf_k),
            database_path=os.getenv(
                "ASKZ_DATABASE_PATH",
                cls.database_path,
            ),
            unanswered_page_size=_env_int(
                "ASKZ_UNANSWERED_PAGE_SIZE",
                cls.unanswered_page_size,
            ),
            chat_rate_limit=os.getenv(
                "ASKZ_CHAT_RATE_LIMIT",
                cls.chat_rate_limit,
            ),
            rate_limit_enabled=_env_bool(
                "ASKZ_RATE_LIMIT_ENABLED",
                cls.rate_limit_enabled,
            ),
            cors_origins=_env_list(
                "ASKZ_CORS_ORIGINS",
                DEFAULT_CORS_ORIGINS,
            ),
            cors_allow_private_network=_env_bool(
                "ASKZ_CORS_ALLOW_PRIVATE_NETWORK",
                cls.cors_allow_private_network,
            ),
            admin_token=os.getenv("ASKZ_ADMIN_TOKEN") or None,
            max_question_chars=_env_int(
                "ASKZ_MAX_QUESTION_CHARS",
                cls.max_question_chars,
            ),
            widget_dir=os.getenv("ASKZ_WIDGET_DIR", cls.widget_dir),
        )
