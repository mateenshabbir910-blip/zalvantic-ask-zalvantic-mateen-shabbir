"""HTTP routes for Ask Zalvantic."""

import hmac
import html
import logging

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse
from starlette.concurrency import run_in_threadpool

from askz.api.database import ANSWERED_STATUS
from askz.api.pipeline import (
    STATUS_GENERATION_ERROR,
    detect_language,
)
from askz.api.privacy import sanitize_question
from askz.api.schemas import ChatRequest, HealthResponse
from askz.api.streaming import sse_event, split_answer_segments

logger = logging.getLogger("askz.api")

LOCAL_CLIENTS = {"127.0.0.1", "::1", "localhost", "testclient"}

SSE_HEADERS = {
    "Cache-Control": "no-cache",
    "Connection": "keep-alive",
    "X-Accel-Buffering": "no",
}


def _safe_log(store, question, answer_status, language):
    """Log a sanitised question; never fail the chat because logging failed."""
    try:
        sanitised = sanitize_question(question)
        store.log_question(
            anonymised_question=sanitised,
            answer_status=answer_status,
            language=language,
            was_answered=answer_status == ANSWERED_STATUS,
        )
    except Exception:
        logger.exception("Could not write question analytics row")


def _require_admin_access(request, settings):
    client_host = request.client.host if request.client else ""

    if client_host not in LOCAL_CLIENTS:
        raise HTTPException(
            status_code=403,
            detail="The unanswered questions page is local-only.",
        )

    if settings.admin_token:
        supplied = request.headers.get("X-Admin-Token", "")

        if not hmac.compare_digest(supplied, settings.admin_token):
            raise HTTPException(
                status_code=403,
                detail="A valid X-Admin-Token header is required.",
            )


def _render_unanswered_page(logs, total, page_size):
    rows = []

    for entry in logs:
        rows.append(
            "<tr>"
            f"<td>{entry.id}</td>"
            f"<td class=\"question\">{html.escape(entry.anonymised_question)}</td>"
            f"<td>{html.escape(entry.answer_status)}</td>"
            f"<td>{html.escape(entry.language)}</td>"
            f"<td>{html.escape(entry.created_at)}</td>"
            "</tr>"
        )

    if rows:
        body = (
            "<table><thead><tr>"
            "<th>ID</th><th>Question</th><th>Status</th>"
            "<th>Language</th><th>Logged (UTC)</th>"
            "</tr></thead><tbody>"
            + "".join(rows)
            + "</tbody></table>"
        )
    else:
        body = "<p class=\"empty\">No unanswered questions have been logged.</p>"

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Unanswered questions — Ask Zalvantic</title>
<style>
  :root {{ color-scheme: light; }}
  body {{
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    background: #f6f7f9;
    color: #1f2933;
  }}
  main {{ max-width: 1080px; margin: 0 auto; padding: 32px 20px 64px; }}
  header {{ margin-bottom: 24px; }}
  h1 {{ font-size: 1.6rem; margin: 0 0 8px; }}
  .meta {{ color: #52606d; font-size: 0.95rem; }}
  .card {{
    background: #fff;
    border: 1px solid #d9e2ec;
    border-radius: 12px;
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.06);
    overflow: hidden;
  }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.92rem; }}
  th, td {{
    text-align: left;
    padding: 12px 14px;
    border-bottom: 1px solid #e4e7eb;
    vertical-align: top;
  }}
  th {{ background: #f0f4f8; font-weight: 600; }}
  tr:last-child td {{ border-bottom: none; }}
  td.question {{ word-break: break-word; }}
  .empty {{ padding: 28px; margin: 0; color: #52606d; }}
  .note {{ margin-top: 16px; font-size: 0.85rem; color: #616e7c; }}
  @media (max-width: 720px) {{
    th, td {{ padding: 10px 8px; }}
    table {{ font-size: 0.85rem; }}
  }}
</style>
</head>
<body>
<main>
  <header>
    <h1>Unanswered questions</h1>
    <p class="meta">
      Total unanswered: <strong>{total}</strong> ·
      Showing up to {page_size} newest first
    </p>
  </header>
  <div class="card">{body}</div>
  <p class="note">
    This page is restricted to local access. Questions are sanitised before
    storage; emails, phone-like numbers, and credentials are redacted.
  </p>
</main>
</body>
</html>"""


def build_router(settings, limiter):
    router = APIRouter()

    @router.get("/", include_in_schema=False)
    def index():
        return {
            "service": settings.service_name,
            "version": settings.service_version,
            "docs": "/docs",
            "health": "/health",
            "chat": "POST /chat (text/event-stream)",
        }

    @router.get(
        "/health",
        response_model=HealthResponse,
        responses={503: {"model": HealthResponse}},
        summary="Service health",
    )
    def health(request: Request):
        store = request.app.state.store
        pipeline = request.app.state.pipeline

        database_ok = False
        try:
            database_ok = bool(store.ping())
        except Exception:
            database_ok = False

        pipeline_ready = bool(getattr(pipeline, "ready", False))

        model_ok = False
        try:
            model_ok = bool(request.app.state.model_checker())
        except Exception:
            model_ok = False

        healthy = database_ok and pipeline_ready and model_ok
        payload = HealthResponse(
            status="ok" if healthy else "degraded",
            service=settings.service_name,
            version=settings.service_version,
            database="connected" if database_ok else "unavailable",
            rag_pipeline="ready" if pipeline_ready else "unavailable",
            model="available" if model_ok else "unavailable",
        )

        return JSONResponse(
            status_code=200 if healthy else 503,
            content=payload.model_dump(),
        )

    async def chat_handler(request: Request, payload: ChatRequest):
        if len(payload.question) > settings.max_question_chars:
            raise HTTPException(
                status_code=422,
                detail=(
                    "question must be at most "
                    f"{settings.max_question_chars} characters"
                ),
            )

        pipeline = request.app.state.pipeline
        store = request.app.state.store
        language = detect_language(payload.question)

        async def event_stream():
            yield sse_event(
                "start",
                {
                    "status": "started",
                    "service": settings.service_name,
                },
            )
            yield sse_event("status", {"stage": "retrieving"})

            try:
                result = await run_in_threadpool(
                    pipeline.answer,
                    payload.question,
                )
            except Exception:
                logger.exception("RAG pipeline failed")
                await run_in_threadpool(
                    _safe_log,
                    store,
                    payload.question,
                    STATUS_GENERATION_ERROR,
                    language,
                )
                yield sse_event(
                    "error",
                    {
                        "message": (
                            "An error occurred while generating an answer. "
                            "Please try again."
                        )
                    },
                )
                return

            await run_in_threadpool(
                _safe_log,
                store,
                payload.question,
                result.answer_status,
                result.language,
            )

            yield sse_event("status", {"stage": "streaming"})

            for segment in split_answer_segments(result.answer):
                if await request.is_disconnected():
                    return

                yield sse_event("token", {"text": segment})

            if result.citations:
                yield sse_event(
                    "sources",
                    {
                        "sources": [
                            {
                                "ref": citation.ref,
                                "heading": citation.heading,
                                "source": citation.source,
                            }
                            for citation in result.citations
                        ]
                    },
                )

            yield sse_event(
                "done",
                {
                    "status": "completed",
                    "answer_status": result.answer_status,
                    "language": result.language,
                },
            )

        return StreamingResponse(
            event_stream(),
            media_type="text/event-stream",
            headers=SSE_HEADERS,
        )

    if settings.rate_limit_enabled:
        chat_handler = limiter.limit(settings.chat_rate_limit)(chat_handler)

    router.add_api_route(
        "/chat",
        chat_handler,
        methods=["POST"],
        responses={
            200: {
                "content": {"text/event-stream": {}},
                "description": "Streaming answer events (SSE).",
            },
            422: {"description": "Invalid question."},
            429: {"description": "Rate limit exceeded."},
        },
        summary="Ask a grounded question (SSE)",
    )

    @router.get(
        "/admin",
        response_class=HTMLResponse,
        include_in_schema=False,
    )
    @router.get(
        "/admin/unanswered",
        response_class=HTMLResponse,
        include_in_schema=False,
    )
    def admin_unanswered(request: Request):
        _require_admin_access(request, settings)
        store = request.app.state.store
        logs = store.unanswered(settings.unanswered_page_size)
        total = store.count_unanswered()

        return HTMLResponse(
            _render_unanswered_page(
                logs,
                total,
                settings.unanswered_page_size,
            )
        )

    return router
