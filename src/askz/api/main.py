"""FastAPI application factory for Ask Zalvantic."""

import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi.errors import RateLimitExceeded
from starlette.concurrency import run_in_threadpool
from starlette.staticfiles import StaticFiles

from askz.api.config import Settings
from askz.api.database import QuestionLogStore
from askz.api.pipeline import RAGPipeline, check_ollama_model
from askz.api.rate_limit import build_limiter, rate_limit_handler
from askz.api.routes import build_router

logger = logging.getLogger("askz.api")


def create_app(
    settings=None,
    pipeline=None,
    store=None,
    model_checker=None,
):
    """Build the API application.

    The injectable arguments exist so tests can replace expensive components
    (the embedding index, Ollama, and the analytics database) without changing
    production behaviour.
    """
    settings = settings or Settings.from_env()
    pipeline = pipeline or RAGPipeline(settings)
    store = store or QuestionLogStore(settings.database_path)

    startup_error = None

    try:
        store.initialize()
    except Exception as exc:
        startup_error = f"{type(exc).__name__}: {exc}"
        logger.exception("Could not initialise the analytics database")

    @asynccontextmanager
    async def lifespan(app):
        nonlocal startup_error
        ensure_ready = getattr(app.state.pipeline, "ensure_ready", None)

        if callable(ensure_ready):
            try:
                await run_in_threadpool(ensure_ready)
            except Exception as exc:
                startup_error = f"{type(exc).__name__}: {exc}"
                logger.exception("Could not initialise the RAG pipeline")

        yield

    app = FastAPI(
        title="Ask Zalvantic API",
        version=settings.service_version,
        description=(
            "Source-grounded question answering over the Zalvantic company "
            "knowledge base. Reuses the existing hybrid retrieval, evidence "
            "packing, guardrails, and validated generation pipeline."
        ),
        lifespan=lifespan,
    )

    limiter = build_limiter(settings)
    app.state.limiter = limiter
    app.state.settings = settings
    app.state.pipeline = pipeline
    app.state.store = store
    app.state.startup_error = startup_error
    app.state.model_checker = model_checker or (
        lambda: check_ollama_model(settings)
    )

    app.add_exception_handler(RateLimitExceeded, rate_limit_handler)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(settings.cors_origins),
        allow_credentials=False,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["Accept", "Content-Type", "X-Admin-Token"],
        allow_private_network=settings.cors_allow_private_network,
        max_age=600,
    )
    app.include_router(build_router(settings, limiter))

    widget_dir = Path(settings.widget_dir)

    if widget_dir.is_dir():
        app.mount(
            "/widget",
            StaticFiles(directory=str(widget_dir), html=True),
            name="widget",
        )

    return app
