# syntax=docker/dockerfile:1

# Ask Zalvantic — local RAG service.
#
# The image contains the FastAPI application and its retrieval dependencies.
# The language model is NOT baked into this image: it is served by the separate
# Ollama container defined in docker-compose.yml and reached over the Compose
# network. The embedding model is downloaded on first start and cached in a
# named volume (see docker-compose.yml).

FROM python:3.13-slim

LABEL org.opencontainers.image.title="Ask Zalvantic" \
      org.opencontainers.image.description="Source-grounded RAG assistant for the Zalvantic knowledge base" \
      org.opencontainers.image.source="https://github.com/mateenshabbir910-blip/zalvantic-ask-zalvantic-mateen-shabbir"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PYTHONPATH=/app/src \
    HF_HOME=/app/.cache/huggingface \
    SENTENCE_TRANSFORMERS_HOME=/app/.cache/sentence-transformers \
    ASKZ_HOST=0.0.0.0 \
    ASKZ_PORT=8000 \
    ASKZ_DATABASE_PATH=/app/data/analytics/askz_analytics.db \
    ASKZ_WIDGET_DIR=/app/widget

WORKDIR /app

# libgomp1 is required by the CPU builds of PyTorch and FAISS. No compilers or
# build tooling are installed because every dependency ships a wheel.
RUN apt-get update \
    && apt-get install -y --no-install-recommends libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Install the CPU-only PyTorch wheel first. The default PyPI Linux wheel
# bundles CUDA libraries and is much larger (about 484 MB for arm64 and
# 539 MB for x86_64). The CPU wheel is about 171 MB / 210 MB and is all this
# service needs. requirements.txt still pins torch==2.15.0, which the installed
# 2.15.0+cpu wheel satisfies.
RUN pip install --no-cache-dir \
    --index-url https://download.pytorch.org/whl/cpu \
    "torch==2.15.0"

# Install dependencies first so source edits do not invalidate this layer.
# The pip cache is a BuildKit cache mount, so it speeds up rebuilds and resumes
# interrupted downloads without adding anything to the final image.
COPY requirements.txt ./
RUN --mount=type=cache,target=/root/.cache/pip \
    PIP_NO_CACHE_DIR=0 pip install -r requirements.txt

# Copy only what the service needs at runtime: importable source, the widget
# static files, and the Markdown knowledge base.
COPY src ./src
COPY widget ./widget
COPY data/raw ./data/raw

# Run as an unprivileged user. The data and cache directories are created here
# so Docker named volumes inherit the correct ownership on first mount.
RUN useradd --create-home --uid 10001 askz \
    && mkdir -p /app/data/analytics /app/.cache/huggingface /app/.cache/sentence-transformers \
    && chown -R askz:askz /app

USER askz

EXPOSE 8000

# The application is only healthy when SQLite, the embedding index, and the
# Ollama model are all ready. A long start period covers the first-run
# embedding-model download.
HEALTHCHECK --interval=30s --timeout=5s --start-period=300s --retries=5 \
    CMD python -c "import urllib.request, sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=4).status == 200 else 1)"

CMD ["python", "-m", "askz.api"]
