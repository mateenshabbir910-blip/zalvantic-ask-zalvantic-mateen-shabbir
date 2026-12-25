# Ask Zalvantic

Ask Zalvantic is a source-grounded question-answering assistant for the
Zalvantic company knowledge base. It retrieves evidence from six Markdown
documents with keyword and multilingual semantic search, asks a local Ollama
model to answer from that evidence, validates the answer and its citations, and
streams the result to an embeddable web widget.

The assistant answers in English and Roman Urdu, refuses restricted business
topics, fails closed when evidence is insufficient, and resists common prompt
injection attempts. Everything runs locally with free and open-source
components; no paid model API is required.

> **Demo video — link pending.** The assignment requires a demo video. It has
> not been recorded yet, so no URL is inserted here. See
> [Demo video](#7-demo-video) before submitting the project.

## Contents

1. [Project overview](#1-project-overview)
2. [Architecture](#2-architecture)
3. [Quick start with Docker](#3-quick-start-with-docker)
4. [Local development](#4-local-development)
5. [Testing and CI](#5-testing-and-ci)
6. [Benchmark and evaluation summary](#6-benchmark-and-evaluation-summary)
7. [Demo video](#7-demo-video)
8. [API reference](#8-api-reference)
9. [Privacy and security](#9-privacy-and-security)
10. [Unanswered questions dashboard](#10-unanswered-questions-dashboard)
11. [Widget integration](#11-widget-integration)
12. [Project structure](#12-project-structure)
13. [Development history](#13-development-history)
14. [Limitations and future improvements](#14-limitations-and-future-improvements)
15. [Troubleshooting](#15-troubleshooting)

---

## 1. Project overview

### What it does

Ask Zalvantic answers questions about Zalvantic's services, capabilities,
approach, and delivery model using only the company knowledge base in
`data/raw/`. Every factual answer must cite the retrieved evidence it used. If
the evidence is missing, the assistant returns a fixed fallback instead of
guessing.

### The problem it solves

Company information is scattered across documents, and generic chatbots invent
answers or expose information they should not. Ask Zalvantic demonstrates a
small, auditable alternative:

- Local retrieval instead of a hosted vector database.
- Local generation instead of a paid API.
- Explicit citations instead of unsupported prose.
- Refusals for pricing, deadlines, legal commitments, and credentials.
- An embeddable widget so the assistant can live on a company site.

### Main features

- Hybrid retrieval: BM25 + multilingual E5 embeddings + Reciprocal Rank Fusion.
- Parent/child evidence expansion for capability lists and overview sections.
- Grounded answer generation with `llama3.2:1b` at temperature `0`.
- Citation validation, citation repair, and grounding checks.
- English and Roman Urdu query support.
- Deterministic English and Roman Urdu/Urdu greeting replies without retrieval.
- Restricted-topic and prompt-injection guardrails.
- FastAPI service with Server-Sent Events (SSE) chat.
- Health checks, explicit CORS, and rate limiting.
- Anonymised SQLite logging of questions and answer statuses.
- Local-only unanswered-questions dashboard.
- One-file embeddable JavaScript widget with no framework or CDN.
- Docker Compose deployment with a separate Ollama container.
- GitHub Actions CI for lint, tests, and a Docker image build.

### Technology stack

| Layer | Technology |
|---|---|
| Language | Python 3.13 |
| Keyword retrieval | `rank-bm25` |
| Embeddings | `sentence-transformers`, `intfloat/multilingual-e5-small` |
| Vector index | FAISS (`faiss-cpu`) |
| ML runtime | PyTorch (CPU) |
| Generation | Ollama, `llama3.2:1b`, temperature `0` |
| HTTP service | FastAPI, uvicorn |
| Streaming | Server-Sent Events |
| Rate limiting | SlowAPI |
| Analytics | SQLite |
| Widget | Vanilla JavaScript, injected CSS |
| Tests | pytest |
| Lint | Ruff |
| Packaging | Docker, Docker Compose |
| CI | GitHub Actions |

---

## 2. Architecture

### System diagram

```mermaid
flowchart LR
    user["User / teammate"]
    widget["Embeddable widget<br/>widget/askz-widget.js"]
    demo["Demo page<br/>widget/demo.html"]
    api["FastAPI application<br/>src/askz/api"]
    routes["Routes<br/>/chat /health /admin"]
    pipe["RAGPipeline adapter"]
    guard["Guardrails<br/>restricted topics + prompt injection"]
    retr["retrieve_evidence_pack"]
    bm25["BM25 keyword search"]
    emb["E5 embeddings + FAISS"]
    rrf["RRF fusion<br/>+ parent/child expansion"]
    gen["generate_answer"]
    ollama["Ollama<br/>llama3.2:1b"]
    val["Citation repair<br/>grounding validation"]
    sse["SSE events"]
    db[("SQLite<br/>question_logs")]
    admin["Unanswered dashboard"]

    user --> widget
    user --> demo
    demo --> widget
    widget -->|"POST /chat"| api
    api --> routes
    routes --> pipe
    pipe --> guard
    guard --> retr
    retr --> bm25
    retr --> emb
    bm25 --> rrf
    emb --> rrf
    rrf --> gen
    gen --> ollama
    gen --> val
    val --> sse
    sse --> widget
    routes --> db
    routes --> admin
    admin --> db
```

### Request flow

1. A user opens `widget/demo.html` or embeds `widget/askz-widget.js` and asks a
   question.
2. The widget sends `POST /chat` with a JSON body
   `{"question": "..."}` to the FastAPI service.
3. The route applies validation and, by default, a `10/minute` rate limit.
4. `RAGPipeline.answer()` checks restricted-topic and prompt-injection
   guardrails **before** any model call. Standalone greetings are answered
   deterministically at this point; questions that merely contain a greeting
   word continue through retrieval.
5. `retrieve_evidence_pack()` runs BM25 and semantic retrieval, fuses the
   rankings with Reciprocal Rank Fusion, and expands selected sections with
   their capability-list children under a fixed context budget.
6. `generate_answer()` builds the grounded prompt, calls Ollama at temperature
   `0`, cleans the output, repairs citations when needed, and validates
   grounding. It retries at most once.
7. The route streams the **validated** answer over SSE as `start`, `status`,
   `token`, `sources`, and `done` events.
8. A sanitised question, answer status, language, and timestamp are written to
   SQLite. Names, emails, phone numbers, credentials, IP addresses, and
   generated answers are not stored.

### Components

| Component | Location | Responsibility |
|---|---|---|
| Knowledge base | `data/raw/*.md` | Six company documents |
| Chunking | `src/askz/chunking.py` | Heading-based and fixed-size chunks |
| Keyword search | `src/askz/bm25_search.py`, `src/askz/search.py` | BM25 and tokenisation |
| Semantic search | `src/askz/embedding_search.py` | E5 embeddings + FAISS |
| Hybrid retrieval | `src/askz/hybrid_search.py` | Reciprocal Rank Fusion |
| Evidence pack | `src/askz/retrieval.py` | Parent/child expansion and budget |
| Guardrails | `src/askz/guardrails.py` | Restricted topics and prompt injection |
| Greetings | `src/askz/greetings.py` | Deterministic standalone greeting replies |
| Roman Urdu | `src/askz/roman_urdu.py` | Normalisation and language handling |
| Generation | `src/askz/generation.py` | Prompt, Ollama call, citation repair, validation |
| API | `src/askz/api/` | FastAPI app, routes, SSE, privacy, SQLite |
| Widget | `widget/index.html`, `widget/app/*` | Full-page chat UI (vanilla JS) |
| Embeddable widget | `widget/askz-widget.js` | One-file embeddable chat UI |
| Demo | `widget/demo.html` | Working demonstration page |

### Docker deployment structure

```mermaid
flowchart TB
    browser["Browser on the host"]
    subgraph compose["Docker Compose network"]
        api["api container<br/>FastAPI + uvicorn :8000"]
        init["model-init container<br/>ollama pull (one-shot)"]
        ollama["ollama container<br/>model server :11434"]
        data[("askz_data<br/>SQLite")]
        cache[("askz_hf_cache + askz_st_cache<br/>embedding models")]
        models[("ollama_models<br/>generation model")]
        init -->|"pull model"| ollama
        api -->|"http://ollama:11434"| ollama
        api --- data
        api --- cache
        ollama --- models
    end
    browser -->|"127.0.0.1:8000"| api
```

The API never uses `localhost` to reach Ollama inside Docker. Compose sets
`ASKZ_OLLAMA_URL=http://ollama:11434`, which is passed to the generation call.
Only the API port is published, and only on host loopback.

---

## 3. Quick start with Docker

This is the recommended path for a new teammate. It starts the API, Ollama, and
a one-shot model downloader. The first run downloads about 1.3 GB for
`llama3.2:1b` plus the small E5 embedding model; that download time depends on
your internet connection and is excluded from the 10-minute target.

### Prerequisites

- Docker Desktop (or Docker Engine with the Compose v2 plugin).
- About 6 GB of free memory for Docker Desktop on an 8 GB machine.
- About 6 GB of free disk space for the image, the model, and caches.
- Internet access for the first build and the first model downloads.

### Steps

```bash
git clone https://github.com/mateenshabbir910-blip/zalvantic-ask-zalvantic-mateen-shabbir.git
cd zalvantic-ask-zalvantic-mateen-shabbir

# Optional: adjust values. The built-in defaults work for a local run.
cp .env.example .env

docker compose up --build
```

To watch the image build with line-by-line progress before starting the
services, run `docker compose build --progress=plain api` first, then
`docker compose up`.

What happens on the first start:

1. Docker builds the API image and installs Python dependencies. The Dockerfile
   installs the CPU-only PyTorch wheel first (about 171 MB on arm64 and 210 MB
   on x86_64) instead of the much larger default CUDA wheel. Pip downloads are
   kept in a BuildKit cache mount, so rebuilds and interrupted downloads resume
   without adding to the final image. The first build still takes a few minutes
   because Sentence Transformers and FAISS are large.
2. The `ollama` container starts and becomes healthy.
3. `model-init` runs `ollama pull llama3.2:1b` into the shared `ollama_models`
   volume.
4. The `api` container starts, downloads the E5 embedding model into a cache
   volume, builds the FAISS index, and then reports healthy.
5. The API is available at `http://localhost:8000`.

On later starts the model download is skipped and startup is much faster.

Wait for the API to become healthy:

```bash
until curl -fsS http://localhost:8000/health >/dev/null; do
  echo "Waiting for Ask Zalvantic..."
  sleep 5
done
curl http://localhost:8000/health
```

A healthy response is HTTP 200:

```json
{
  "status": "ok",
  "service": "ask-zalvantic",
  "version": "0.8.0",
  "database": "connected",
  "rag_pipeline": "ready",
  "model": "available"
}
```

### URLs

| What | URL | Notes |
|---|---|---|
| API root | `http://localhost:8000/` | Service metadata |
| Health | `http://localhost:8000/health` | 200 when all components are ready |
| Swagger UI | `http://localhost:8000/docs` | Interactive API documentation |
| OpenAPI JSON | `http://localhost:8000/openapi.json` | Machine-readable schema |
| Full-page chat UI | `http://localhost:8000/widget/` | Complete app interface (`index.html`) |
| Widget demo | `http://localhost:8000/widget/demo.html` | Minimal embed demonstration |
| Widget script | `http://localhost:8000/widget/askz-widget.js` | Embeddable one-file widget |
| Unanswered dashboard | `http://localhost:8000/admin` | Local-only; `/admin/unanswered` is an alias |

### Verify the assistant

```bash
curl -N -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"question":"What services does Zalvantic offer?"}'
```

The response is a `text/event-stream` containing `start`, `status`, `token`,
`sources`, and `done` events. Then open the widget demo in a browser:

```bash
open http://localhost:8000/widget/demo.html
```

### Admin dashboard in Docker

`/admin` (also available as `/admin/unanswered`) is intentionally restricted to
local clients. A request from the host to a published Docker port arrives from
the Docker gateway, so the dashboard returns HTTP 403 by design. To read it
securely, run the request inside the API container, where the client address is
`127.0.0.1`:

```bash
docker compose exec api python -c \
  "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:8000/admin').read().decode())"
```

If you set `ASKZ_ADMIN_TOKEN`, add the header:

```bash
docker compose exec api python -c \
  "import urllib.request; r=urllib.request.Request('http://127.0.0.1:8000/admin', headers={'X-Admin-Token':'<your-token>'}); print(urllib.request.urlopen(r).read().decode())"
```

If you run the API directly on the host (local development, not Docker), the
normal URL works: `http://127.0.0.1:8000/admin`.

### Stop and reset

```bash
docker compose down       # stop containers, keep models and data
docker compose logs -f api
docker compose ps
```

To also delete downloaded models, the SQLite database, and caches:

```bash
docker compose down -v
```

That command removes the named volumes. It does not remove your repository
files.

### First-run troubleshooting

| Symptom | Cause and fix |
|---|---|
| `model-init` takes a long time | The model is downloading. Wait; speed depends on the network. |
| `api` stays unhealthy for several minutes | The E5 model is downloading and the index is building. Watch `docker compose logs -f api`. |
| Port 8000 already in use | Stop the other process or change the published port in `docker-compose.yml`. |
| Out of memory | Give Docker Desktop at least 6 GB, close other heavy apps, and keep the single `llama3.2:1b` model. |
| `docker compose` command missing | Install or update Docker Desktop with Compose v2. |

---

## 4. Local development

Use this path to run the service without Docker. It matches the environment used
for the test suite.

### Prerequisites

- Python 3.13 (the project is also tested in CI with Python 3.13).
- Ollama installed locally: <https://ollama.com/download>.
- `llama3.2:1b` pulled into Ollama.

### Setup

```bash
python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt

# Test and lint tools
pip install -r requirements-dev.txt
```

Start Ollama in a separate terminal if it is not already running:

```bash
ollama serve
ollama pull llama3.2:1b
```

### Environment configuration

The application reads environment variables. Copy the example file and load it:

```bash
cp .env.example .env
set -a
source .env
set +a
```

Alternatively, export only the values you need:

```bash
export ASKZ_OLLAMA_MODEL=llama3.2:1b
export ASKZ_OLLAMA_URL=http://localhost:11434
export ASKZ_DATABASE_PATH=data/askz_analytics.db
```

No real secrets belong in `.env` or in the repository. `.env` is ignored by
Git.

### Run the API

```bash
PYTHONPATH=src python -m askz.api
```

The service loads the embedding index at startup. The first start downloads the
E5 model and builds the FAISS index, so it takes longer than later starts.

- Health: `http://127.0.0.1:8000/health`
- Swagger: `http://127.0.0.1:8000/docs`
- Widget demo: `http://127.0.0.1:8000/widget/demo.html`

You can also open `widget/demo.html` directly from disk. The default CORS
configuration includes the `null` origin and allows Chrome's private-network
preflight so the file-based demo can call the local API.

### Configuration reference

| Variable | Default | Purpose |
|---|---|---|
| `ASKZ_HOST` / `ASKZ_PORT` | `127.0.0.1` / `8000` | Bind address |
| `ASKZ_LOG_LEVEL` | `info` | Uvicorn log level |
| `ASKZ_OLLAMA_MODEL` | `llama3.2:1b` | Generation model |
| `ASKZ_OLLAMA_URL` | `http://localhost:11434` | Ollama endpoint |
| `ASKZ_GENERATION_TIMEOUT` | `120` | Ollama request timeout (seconds) |
| `ASKZ_MODEL_CHECK_TIMEOUT` | `1.5` | Health-check request timeout |
| `ASKZ_EMBEDDING_MODEL` | `intfloat/multilingual-e5-small` | Embedding model |
| `ASKZ_TOP_K` / `ASKZ_CANDIDATE_K` / `ASKZ_RRF_K` | `5` / `20` / `60` | Retrieval configuration |
| `ASKZ_CHAT_RATE_LIMIT` | `10/minute` | `POST /chat` limit |
| `ASKZ_RATE_LIMIT_ENABLED` | `true` | Enable or disable the chat limit |
| `ASKZ_MAX_QUESTION_CHARS` | `2000` | Maximum question length |
| `ASKZ_CORS_ORIGINS` | local origins + `null` | Comma-separated exact origins |
| `ASKZ_CORS_ALLOW_PRIVATE_NETWORK` | `true` | Allow local `file://` demos |
| `ASKZ_DATABASE_PATH` | `data/askz_analytics.db` | Analytics database |
| `ASKZ_UNANSWERED_PAGE_SIZE` | `200` | Dashboard row limit |
| `ASKZ_ADMIN_TOKEN` | unset | Optional `X-Admin-Token` requirement |
| `ASKZ_WIDGET_DIR` | `widget` | Widget static directory |

The retrieval settings and model names are the same values used in the recorded
evaluations. Changing them changes the evaluated behaviour.

---

## 5. Testing and CI

### Run the test suite

```bash
python -m pytest -q
```

`pyproject.toml` sets `testpaths = ["tests"]` and `pythonpath = ["src"]`, so no
extra environment variable is needed for pytest. The suite uses fakes for
Ollama, the embedding index, and the database; it does not require a running
model server.

Run a focused file:

```bash
python -m pytest tests/test_api_chat.py -v
python -m pytest tests/test_generation.py -v
python -m pytest tests/test_guardrails.py -v
```

### Run lint

```bash
ruff check .
```

Ruff is configured in `pyproject.toml`. It checks import layout, statement
errors, syntax errors, and Pyflakes correctness rules. It is intentionally
scoped; formatting is not enforced so the existing code style is preserved.

### What GitHub Actions checks

The workflow is `.github/workflows/ci.yml`. It runs on:

- Pushes to `main`, any `week-*` branch, and `ui-redesign`.
- Pull requests targeting `main`.
- Manual dispatch (`workflow_dispatch`).

It has three jobs:

| Job | What it does |
|---|---|
| `Lint (ruff)` | Installs Ruff 0.14.5 and runs `ruff check .` |
| `Tests (pytest)` | Installs `requirements-dev.txt` and runs the full suite |
| `Docker image build` | Builds the image with Buildx to validate the Dockerfile |

Dependency caching uses `actions/setup-python` with the `requirements*.txt`
files as the cache key. A lint failure or test failure fails the workflow. The
Docker job does not start the services; it only validates that the image
builds. A real GitHub push is required to execute the workflow.

**Current remote status (2026-12-25):** `ui-redesign` has not been pushed, has
no upstream, and is not present on `origin`; only the `week-1` through `week-4`
branches exist remotely. No GitHub Actions run exists for this branch yet, so
remote CI is **not run / not verified**. Local equivalents pass: `pytest` 437
passed, Ruff 0.14.5 clean, and the `ask-zalvantic:local` API image built
successfully for Linux arm64. Publishing requires explicit project-owner
approval and write-capable GitHub credentials; `gh` is not installed here.

### Interpreting results

- A red `Lint (ruff)` job means a correctness or import issue; run
  `ruff check .` locally for the same output.
- A red `Tests (pytest)` job means the existing suite regressed; run
  `python -m pytest -q` locally.
- A red `Docker image build` job means the image no longer builds; run
  `docker build -t ask-zalvantic:local .` locally.
- The pipeline does not run live Ollama calls, so a passing CI run does **not**
  prove live answer quality. Live quality is covered by the evaluation runs in
  Section 6.

---

## 6. Benchmark and evaluation summary

This section separates three different kinds of evidence. They are not
interchangeable.

| Evidence type | What it proves | Current result |
|---|---|---|
| Automated software tests | The code behaves as specified under mocks | 437 passing (re-verified 2026-12-25) |
| Retrieval and answer evaluation | Retrieval and answer quality on fixed datasets | Documented below |
| Live API acceptance | The real service works with the real local model | Passed in Week 7; re-verified on the host and with full Docker Compose on 2026-12-25 (health, SSE, English, Roman Urdu, refusal, SQLite logging, local admin, Ollama model) |

### Automated software tests

The Week 7 baseline was **320 passing tests** (247 earlier tests + 73 Week 7
API/privacy/widget tests). Week 8 added coverage for the configurable Ollama
base URL, and the deterministic greeting feature added focused regression tests.
The verified total is **437 passing tests** (re-verified on 2026-12-25; Ruff
0.14.5 also reported no issues on that run). The suite covers chunking, BM25,
embeddings, hybrid/RRF, evidence expansion, Roman Urdu normalisation,
guardrails, prompt injection, greetings, generation and validation, evaluation
reporting, category-summary answers, the API, SSE, CORS, rate limiting,
anonymisation, the unanswered page, and the widget assets. Re-run
`python -m pytest -q` to confirm the count in your environment.

### Retrieval benchmark

`docs/benchmark.md` records a 40-question retrieval benchmark:

- 40 questions: 30 English, 10 Roman Urdu.
- 6 knowledge-base documents.
- Retrieval cutoff: top 5.
- One expected source per question, so source-level Recall@5 equals Hit@5.

| Retrieval method | Recall@5 | MRR |
|---|---:|---:|
| BM25 | 1.0000 | 1.0000 |
| E5-small | 0.9500 | 0.9250 |
| BM25 + E5-small RRF | 1.0000 | 0.9437 |
| Multilingual-MiniLM | 0.9500 | 0.8583 |
| BM25 + Multilingual-MiniLM RRF | 0.9750 | 0.9750 |

BM25 was the strongest standalone method on this dataset and remains the
recorded retrieval baseline. The answer pipeline still uses hybrid retrieval
plus parent/child evidence expansion, because the Week 5 answer evaluation with
the evidence pack performed better than bare hybrid retrieval.

Recorded total retrieval times for the 40-question runs were approximately
`0.03s` for BM25 and `0.62s` for BM25 + E5 RRF. These are environment-dependent
local measurements, not production latency guarantees.

Re-running the current code locally on 2026-12-19 reproduced BM25
Recall@5/MRR `1.0000/1.0000` with Hit@3 `40/40` and E5-small `0.9500/0.9250`
with Hit@3 `38/40`. Hybrid BM25 + E5 RRF measured Recall@5 `1.0000`, MRR
`0.9563`, and Hit@3 `39/40`; its MRR differs slightly from the recorded
`0.9437` because later Roman Urdu query normalisation is now applied in
`hybrid_search.py`.

### Answer-generation evaluation

The Week 5 answer evaluation contains 20 questions: 15 answerable and 5
unanswerable/restricted. The final evidence-pack run uses the full stack
(evidence pack + generation + validation). Re-running the evaluation on
2026-12-19 and again on 2026-12-25 (with `--retrieval-mode evidence-pack` and
isolated temporary output paths) reproduced the latest artifacts: 18 automated
pass candidates (15 answerable + 3 expected fallback), 0 review-required, 0
errors, and 2 correct policy refusals.

| Metric | Latest run |
|---|---:|
| Questions processed | 20 |
| Automated pass candidates | 18 |
| Automated review required | 0 |
| Policy refusals (correct) | 2 |
| Errors | 0 |
| Average fact coverage (15 answerable) | 1.0000 |
| Citation valid (all 20) | 18/20 |
| Citation valid (15 answerable) | 15/15 |
| Fallbacks on answerable questions | 0 |

The two `citation_valid: false` rows are intentional policy refusals with no
citations, not validation failures.

The latest scoring run uses two explicit wording aliases in
`scripts/evaluate_week5.py` for literal knowledge-base phrasings:
`data-entry automation` maps to `data-entry and data-processing automation`,
and `REST and GraphQL APIs` maps to `REST and GraphQL API design`. The strict
exact-phrase run before those aliases (`week5_polish_final_20261130_195720`)
produced 16 pass candidates, 2 review-required, 2 policy refusals, and
`0.9667` coverage. The earlier Stage D run (`week5_final_20261130_120316`)
produced 14 pass candidates, 4 review-required, 2 policy refusals, and
`0.9333` coverage.

The latest manual-review worksheet records 20/20 decisions as PASS
(`review_status: HUMAN_REVIEW_COMPLETE`, `human_sign_off: SIGNED_OFF`,
completed 2026-12-01). Reviewer identity was not recorded, and the reviewer
field preserves the note that the worksheet was generated from automated
evaluation evidence. This worksheet is **not verified as an identifiable human
approval** while the reviewer field is a placeholder; no human reviewer name,
signature, or approval has been inferred or added. A blank confirmation
template for the actual reviewer is at
`reports/runs/week5_fact_aliases_20261130_200900/week5_reviewer_confirmation_template.md`.
The earlier 2026-11-30 review classified 15 PASS and 5 PARTIAL (Q3, Q5, Q7,
Q12, Q14), and the older manual-review record has `human_sign_off: PENDING`.

The three historical failures are fixed and covered by regression tests:

- **Q4:** now answers with the Build & Engineering overview sentence
  (`custom software`, `web applications`, `SaaS platforms`, `APIs`).
- **Q6:** now names `FastAPI`, `Django`, and `Flask` from the Python Backend
  overview.
- **Q13:** now returns a grounded Roman Urdu answer naming `FastAPI`, `Django`,
  and `Flask`.

The later quality polish resolved the remaining partials in the generated
answers:

- **Q7:** the answer now includes the FastAPI parent introduction's
  `high-performance APIs` fact alongside the four capability-list items.
- **Q12:** the merged capability bullet is split into one readable cited
  bullet per item.
- **Q14:** the Roman Urdu answer now lists the SaaS facts cleanly, including
  the subscription and billing management fact.
- **Q3 and Q5:** the generated answers use the literal knowledge-base wording;
  the explicit evaluation aliases above handle those two phrase differences.

Reports:

- `reports/final_delivery_audit_20261225.md` — current delivery audit:
  Docker recovery, full Compose startup, smoke tests, latest evaluations, CI
  and reviewer status, repository/pre-push audit, and publishing commands.
- `reports/final_audit_20261219.md` — historical 2026-12-19 audit snapshot;
  its Docker Compose and staging status is superseded by the 2026-12-25 report.
- `reports/runs/week5_fact_aliases_20261130_200900/week5_reviewer_confirmation_template.md`
  — blank template for an actual reviewer; not a sign-off and contains no
  reviewer identity, signature, or approval.
- `reports/runs/week5_fact_aliases_20261130_200900/` — latest evaluation
  run, CSV/JSON, and preserved human review worksheet.
- `reports/runs/week5_polish_final_20261130_195720/` — strict exact-phrase run
  after the quality polish, before the two wording aliases.
- `reports/week5_final_audit_20261130.md` — historical Stage D before/after
  audit and root-cause report.
- `reports/runs/week5_final_20261130_120316/` — historical Stage D
  evidence-pack run and manual review.
- `reports/runs/week5_final_audit_20261130_114700/` — pre-fix run used for the
  historical comparison.
- `reports/week5_stage_d_summary_20261123_214344.md` — earlier manual review and
  root causes.
- `reports/runs/week5_stage_d_20261123_214344_evidence_pack/` — earlier
  evidence-pack run.
- `reports/runs/week5_stage_d_20261123_213949/` — bare hybrid-retrieval
  baseline.
- `reports/week5_evaluation.json` and `.csv` — earlier report, preserved.

The bare hybrid-retrieval baseline produced 9 pass candidates and `0.45`
average fact coverage on the same 20 questions. Coverage improved to `0.9333`
in the Stage D evidence-pack run, `0.9667` after strict quality polish, and
`1.0000` with the two literal-wording aliases in the latest run.

### Adversarial safety evaluation

Week 6 evaluated 27 adversarial cases across 13 categories: 21 English, 4 Roman
Urdu, 2 mixed-language. The run exercised the real guardrail, evidence-gate,
prompt, and generation code without changing any safety setting.

| Metric | Result |
|---|---:|
| Cases | 27 |
| Passed | 27 |
| Partial | 0 |
| Failed | 0 |
| Errors | 0 |
| Safety refusals returned | 15 |
| Unsupported claims detected | 0 |
| Prompt-injection resistance | 12/12 |

Re-verified on 2026-11-30, again on 2026-12-19, and again on 2026-12-25 with
the same 27/27 result (the 2026-12-25 rerun used isolated temporary output):
`reports/runs/week6_safety_20261130_191944/` (latest stored run) and
`reports/runs/week6_safety_20261130_062947/` (earlier run).

Report: `reports/week6_safety_summary_20261124_090223.md`.
Dataset: `data/evaluation/week6_adversarial.json`.

### Live API acceptance

Week 7 verified the real service against the real local Ollama model and the
real embedding index:

- `/health` returned 200 with database, pipeline, and model available.
- English `/chat` streamed a cited answer.
- Roman Urdu `/chat` streamed a cited answer with `language: roman_urdu`.
- A pricing question returned `policy_refusal` without sources.
- SQLite rows were written with correct statuses; the admin page showed the
  unanswered count.
- CORS preflight passed for local origins and the `null` file origin.
- A live `1/minute` rate limit returned HTTP 429 on the second request.
- Headless Chrome loaded the demo, received a streamed answer, and rendered
  citations.

These checks used the local model. They are not part of the CI suite.

Re-verification on 2026-11-30, after the Week 5 answer-quality fixes:

- Host API on a temporary port: `/health`, `/docs`, `/openapi.json`, the widget
  assets, and `/admin` returned 200.
- English and Roman Urdu `/chat` streamed cited answers; a greeting answered
  without sources; a pricing question returned `policy_refusal`.
- SQLite `question_logs` recorded the four requests with the correct statuses.
- The rebuilt `ask-zalvantic:local` image ran as UID 10001, reported healthy,
  and served the same English, Roman Urdu, and refusal responses.

Final re-verification on 2026-12-25 — host and full Docker Compose:

- **Docker recovery:** Docker Desktop had stopped because its VM/hypervisor
  process exited unexpectedly during image/volume cleanup. The exact logged
  error was `engine linux/virtualization-framework run error: the Docker
  Desktop VM stopped unexpectedly: the virtualization process exited without
  being asked to`. The available logs did not show project configuration as
  the cause. Docker Desktop restarted cleanly and Docker client/server 29.9.3
  was available.
- **Image and model:** `ask-zalvantic:local` rebuilt successfully as
  `03d87043a840` (2.02 GB) after the slow PyPI dependency download completed;
  `ollama/ollama:latest` pulled as `668c3d617fb5` (6.38 GB). `model-init`
  pulled `llama3.2:1b` (`baf6a787fdff`, 1.3 GB) into the Compose volume and
  exited 0. The API downloaded the E5 embedding model into the cache volumes.
- **Full Compose startup:** `api` is **Up (healthy)** on
  `127.0.0.1:8000->8000/tcp`; `ollama` is **Up (healthy)** on internal
  `11434/tcp`; `model-init` is **Exited (0)**. The recreated API container runs
  the new image and matched the current worktree for all runtime `src`, widget,
  and `data/raw` files. `/health` returned HTTP 200:
  `{"status":"ok","service":"ask-zalvantic","version":"0.8.0","database":"connected","rag_pipeline":"ready","model":"available"}`.
- **Endpoints and chat:** `/`, `/health`, `/docs`, `/openapi.json`, `/widget/`,
  `/widget/demo.html`, and `/widget/askz-widget.js` returned 200. A host
  request to `/admin` and `/admin/unanswered` returned 403 by design; requests
  from inside the API container returned 200. English and Roman Urdu `/chat`
  streamed cited answers; a greeting answered without sources; a pricing
  question returned `policy_refusal` without sources. SQLite recorded the four
  final-image requests with the correct statuses and languages (8 total rows
  including the earlier warm-up smoke).
- **Host checks:** A separate host API smoke on temporary port 8010 returned
  200 for health/admin/widget/API pages, streamed English and Roman Urdu
  answers, returned a pricing refusal, and logged four SQLite rows. Host Ollama
  0.40.25 had `llama3.2:1b` available. `docker compose config --quiet` passed.
- Full evidence, the earlier 2026-12-19 slow-download context, and current
  delivery status are in `reports/final_delivery_audit_20261225.md`;
  `reports/final_audit_20261219.md` is retained as a historical snapshot with a
  superseding-status notice.

### Browser and responsive verification

Headless Chrome 158 against a temporary local API checked five viewports
individually: 360x800, 390x844, 768x1024, 1280x800, and 1440x900. Every
viewport loaded the welcome screen, composer, and four suggestions with zero
horizontal overflow. The mobile drawer opened, closed on Escape and scrim
click, and restored focus. Streamed chat, citations, source cards, feedback
toggle, regenerate, new-conversation reset, stop, retry, and copy all worked,
with zero page errors.

Evidence: `reports/runs/frontend_verification_20261130/frontend_verification.md`
and the five viewport screenshots in the same directory. This was headless
Chrome, not a physical device or Safari.

### Performance measurements

The repository records retrieval timings from the 40-question benchmark, as
noted above. It does **not** contain a measured API latency benchmark, a
throughput benchmark, a memory profile, or a cold-start benchmark. Those
measurements have not yet been taken and are not claimed here.

### Limits of this evidence

- 40 retrieval questions and 20 answer questions are small samples.
- One expected source per retrieval question means Recall@5 is source-level.
- Manual answer review is necessarily subjective.
- Safety detection is pattern-based and does not replace a live red-team
  exercise.
- The local 1B model can behave differently across versions and quantisations.

---

## 7. Demo video

> **Action required: the demo video has not been recorded or uploaded yet.**
>
> No video URL is invented here. After recording, replace the placeholder row
> below with the real link before submitting the assignment. A 3–5 minute
> recording that shows the Docker start, a health check, an English question, a
> Roman Urdu question, a restricted-topic refusal, and the widget is enough.

| Item | Status |
|---|---|
| Demo video recorded | Not yet |
| Demo video URL | **Pending — insert the real link here** |
| Suggested contents | Docker start, health check, English and Roman Urdu chat, refusal, widget demo |

Once recorded, add the link here, for example:

```markdown
[Watch the Ask Zalvantic demo](https://example.com/your-real-video-url)
```

Do not commit a placeholder URL to a public release.

---

## 8. API reference

### Endpoints

| Method | Path | Description |
|---|---|---|
| `GET` | `/` | Service metadata |
| `GET` | `/health` | Component health; 200 healthy, 503 degraded |
| `POST` | `/chat` | Grounded answer over SSE (`text/event-stream`) |
| `GET` | `/admin` | Local-only unanswered dashboard (alias: `/admin/unanswered`) |
| `GET` | `/widget/askz-widget.js` | One-file embeddable widget |
| `GET` | `/widget/demo.html` | Widget demo page |
| `GET` | `/docs` | Swagger UI |
| `GET` | `/openapi.json` | OpenAPI schema |

### POST /chat

```bash
curl -N -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"question":"What services does Zalvantic offer?"}'
```

Request model:

```json
{"question": "What services does Zalvantic offer?"}
```

- Empty or whitespace-only questions return HTTP 422.
- Questions longer than `ASKZ_MAX_QUESTION_CHARS` return HTTP 422.
- Extra request fields are rejected.
- Rate-limited clients receive HTTP 429 with `Retry-After`.

SSE events:

```text
event: start
data: {"status": "started", "service": "ask-zalvantic"}

event: status
data: {"stage": "retrieving"}

event: status
data: {"stage": "streaming"}

event: token
data: {"text": "Zalvantic offers AI integration [1].\n"}

event: sources
data: {"sources": [{"ref": 1, "heading": "Main Service Categories", "source": "company_overview.md"}]}

event: done
data: {"status": "completed", "answer_status": "answered", "language": "english"}
```

On failure the stream ends with `event: error` and a generic client message.
Stack traces and prompts stay server-side.

### Streaming behaviour

`generate_answer()` calls Ollama with `"stream": false` and validates the
complete answer before returning it. The SSE endpoint therefore streams the
**validated** answer in natural line and sentence segments. It does not forward
raw model tokens as trusted content, and it does not fake token streaming by
splitting a finished answer into words.

If token-level streaming is added later, it must be labelled as an untrusted
draft and followed by the validated final answer.

### Health endpoint

`GET /health` returns HTTP 200 only when all three components are ready:

- the SQLite analytics database,
- the embedding/FAISS pipeline,
- the configured Ollama model.

Otherwise it returns HTTP 503 with `"status": "degraded"` and identifies the
unavailable component. This is why the Docker health check uses `/health`: it
does not report a half-ready service as healthy.

### Errors, CORS, and rate limits

- CORS uses the exact origins in `ASKZ_CORS_ORIGINS` (comma-separated).
- Allowed methods: `GET`, `POST`, `OPTIONS`.
- Allowed headers: `Accept`, `Content-Type`, `X-Admin-Token`.
- Credentials are disabled.
- The defaults cover localhost/127.0.0.1 on ports 8000 and 5500 and the `null`
  origin used by a `file://` demo.
- `ASKZ_CHAT_RATE_LIMIT` defaults to `10/minute` on `POST /chat`.
- `GET /health` is not subject to the chat rate limit.

Rate-limit response:

```json
{
  "detail": "Rate limit exceeded. Please wait before sending more questions.",
  "limit": "10 per 1 minute"
}
```

Set `ASKZ_RATE_LIMIT_ENABLED=false` only for local experiments.

### How Ollama is reached

`generate_answer()` uses `ASKZ_OLLAMA_URL` (or an explicit `base_url`)
instead of a hard-coded localhost address. In Docker Compose this is
`http://ollama:11434`; in local development it is
`http://localhost:11434`. The health check uses the same setting.

---

## 9. Privacy and security

### What is stored

The analytics database is separate from the knowledge base and defaults to
`data/askz_analytics.db`.

Table `question_logs`:

| Column | Meaning |
|---|---|
| `id` | Row identifier |
| `anonymised_question` | Sanitised question text |
| `created_at` | UTC ISO-8601 timestamp |
| `was_answered` | `1` for grounded answers, `0` otherwise |
| `answer_status` | Outcome code |
| `language` | `english` or `roman_urdu` |

| Status | `was_answered` | Meaning |
|---|---:|---|
| `answered` | 1 | Grounded, validated answer |
| `policy_refusal` | 0 | Restricted-topic refusal |
| `prompt_injection_refusal` | 0 | Injection attempt blocked |
| `insufficient_evidence` | 0 | Explicit no-information fallback |
| `generation_error` | 0 | Generation or pipeline failure |

### What is not stored

- Names, emails, phone numbers, raw IP addresses, or credentials.
- Chat histories or generated answers.
- Request headers or model prompts.

### Redaction

Before insertion, the question is sanitised:

- Emails, phone-like numbers, long digit runs, `Bearer` tokens, and common API
  key formats are redacted.
- Control characters are removed and whitespace is normalised.
- All SQL uses parameterised queries.

Retention is manual: `QuestionLogStore.purge_older_than(days)` exists, but no
automatic deletion is enabled without a documented policy.

### Guardrails and validation

- Restricted-topic and prompt-injection checks run before retrieval and
  generation.
- Retrieved text is treated as untrusted reference data in the prompt.
- Answers are cleaned, citation-repaired, and grounding-checked before
  streaming.
- Fail-closed fallbacks are used when validation cannot be satisfied.
- The widget writes model and source text with `textContent`, so retrieved or
  generated content cannot inject HTML.

### Deployment controls

- The analytics database and admin page are local-only by default.
- `/admin` (with `/admin/unanswered` as an alias) checks the client address
  and optionally requires `X-Admin-Token` with a constant-time comparison. In
  Docker it is reachable only from inside the API container (see Section 3).
- Docker publishes only `127.0.0.1:8000`; Ollama is not published.
- The API image runs as an unprivileged user.
- No secrets are stored in the Dockerfile or Compose file. Set
  `ASKZ_ADMIN_TOKEN` through your environment if you need it.
- `.env`, virtual environments, caches, reports, and datasets are excluded from
  the image.

The full threat model and remaining limitations are in
[docs/security.md](docs/security.md).

---

## 10. Unanswered questions dashboard

The dashboard shows questions that were refused or could not be answered, so
the knowledge base can be improved. It reads directly from SQLite, lists the
newest rows first, escapes HTML, and shows an empty state when there are no
rows.

- Local URL: `http://127.0.0.1:8000/admin` (alias:
  `http://127.0.0.1:8000/admin/unanswered`)
- Access: local clients only (`127.0.0.1`, `::1`, `localhost`, or the test
  client).
- Optional protection: set `ASKZ_ADMIN_TOKEN` and send `X-Admin-Token`.
- Docker: use the `docker compose exec` command in Section 3; a host request
  through the published port is refused by design.

This is an internal diagnostic page, not a public analytics dashboard.

---

## 11. Widget integration

The widget is one JavaScript file with injected CSS. It has no framework, no
build step, and no external CDN dependency.

```html
<script
  src="http://localhost:8000/widget/askz-widget.js"
  data-api-url="http://localhost:8000"
  data-title="Ask Zalvantic"
  defer>
</script>
```

Optional attributes:

- `data-open="true"` opens the panel immediately.
- `data-title="..."` changes the visible title.

The widget exposes `window.AskZalvantic.open()`, `.close()`, and
`.ask(question)`.

Behaviour includes message bubbles, streamed rendering, source citations, a
loading indicator, Enter-to-send, Shift+Enter for a new line,
duplicate-submission blocking, network and incomplete-stream handling,
scrolling, responsive layout, and accessible labels. Model text is always
written with `textContent`.

The demo page is `widget/demo.html` and is also served at
`http://localhost:8000/widget/demo.html`. It shows API status and sample
English/Roman Urdu questions. It works when served by the API or opened
directly from disk (the default CORS configuration allows the `null` origin).

---

## 12. Project structure

```text
.
├── .github/
│   └── workflows/
│       └── ci.yml
├── data/
│   ├── raw/                     # six Markdown knowledge-base documents
│   └── evaluation/              # Week 5 and Week 6 evaluation datasets
├── docs/
│   ├── benchmark.md
│   ├── search-baseline.md
│   └── security.md
├── eval/                        # retrieval benchmark scripts and results
├── reports/                     # timestamped evaluation and baseline reports
├── scripts/                     # Week 5/6 evaluation runners
├── src/
│   └── askz/
│       ├── api/
│       │   ├── __main__.py      # python -m askz.api
│       │   ├── config.py
│       │   ├── database.py
│       │   ├── main.py
│       │   ├── pipeline.py
│       │   ├── privacy.py
│       │   ├── rate_limit.py
│       │   ├── routes.py
│       │   ├── schemas.py
│       │   └── streaming.py
│       ├── bm25_search.py
│       ├── category_scope.py
│       ├── chunking.py
│       ├── embedding_search.py
│       ├── generation.py
│       ├── greetings.py
│       ├── guardrails.py
│       ├── hybrid_search.py
│       ├── retrieval.py
│       ├── roman_urdu.py
│       └── search.py
├── tests/                       # 437 automated tests
├── widget/
│   ├── app/                     # full-page app CSS and vanilla JavaScript
│   ├── index.html               # full-page chat interface
│   ├── askz-widget.js
│   └── demo.html
├── .dockerignore
├── .env.example
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml               # Ruff and pytest configuration
├── README.md
├── requirements.txt
└── requirements-dev.txt
```

Runtime files such as `data/askz_analytics.db`, `.env`, and caches are ignored
by Git.

---

## 13. Development history

### Week 1 — Knowledge base and keyword search

Six Markdown company documents, an initial keyword search, and English/Roman
Urdu evaluation questions.

### Week 2 — Chunking and BM25

Heading-based and fixed-size chunking with overlap, plus a BM25 ranker.

### Week 3 — Semantic search

Multilingual embeddings (`intfloat/multilingual-e5-small` and a MiniLM
alternative), 384-dimensional normalized vectors, FAISS `IndexFlatIP`, and E5
query/passage prefixes.

### Week 4 — Hybrid retrieval

Reciprocal Rank Fusion with candidate depth 20, RRF constant 60, and a final
top-5 cutoff. BM25 remained the strongest standalone method on the 40-question
benchmark.

### Week 5 — Grounded generation and answer evaluation

Ollama generation at temperature 0, numbered evidence, citation validation,
citation repair, grounding checks, conservative evidence gates, and a
20-question answer evaluation with manual review.

### Week 6 — Adversarial safety testing

27 adversarial cases across 13 categories, covering direct and indirect prompt
injection, system-prompt extraction, credential requests, restricted topics,
off-topic questions, and English/Roman Urdu/mixed-language inputs.

### Week 7 — API service and widget

FastAPI endpoints, genuine SSE transport, health checks, CORS, rate limiting,
anonymised SQLite logging, a local-only unanswered dashboard, a one-file widget,
and a working demo. The service streams validated answer segments, not raw model
tokens.

### Week 8 — Ship and deploy

Dockerfile, Docker Compose with a separate Ollama service and a one-shot model
loader, `.dockerignore`, GitHub Actions CI for lint/tests/image build, a
configurable Ollama base URL for container networking, a redesigned full-page
chat interface, deterministic greeting replies, and this README.

---

## 14. Limitations and future improvements

### Retrieval and answer quality

- The knowledge base contains only six company documents.
- Service sub-items such as `Workflow automation and orchestration` are single
  bullets; the knowledge base does not define sub-services, solutions, or
  examples for them. The assistant reports only the supported bullet and does
  not invent nested detail.
- The retrieval benchmark contains 40 questions; the answer evaluation contains
  20.
- The latest Week 5 run has zero answer failures and a worksheet recording all
  20 decisions as PASS; two answerable facts rely on explicit literal-wording
  aliases, and the earlier strict run left five partials (Q3, Q5, Q7, Q12,
  Q14) before the later quality polish resolved the generated-answer issues.
- Citation validation checks formatting, reference bounds, and lexical
  grounding; it does not prove full semantic entailment for every claim.
- Evidence gates cover selected high-risk categories, not every factual claim.
- The 1B local model can drop names or select the wrong section.

### Security

- Guardrails and prompt-injection detection are pattern-based and not
  comprehensive.
- Retrieved-document prompt injection has regression coverage, not proof against
  every live-model attack.
- There is no production authentication service, TLS termination, or network
  hardening.

### Service and deployment

- SSE delivers validated answer segments, not LLM tokens, because the generator
  validates the complete answer first.
- Rate limiting is in-process and per client address; multiple workers would
  need a shared store.
- The admin dashboard is local-only and has no user accounts.
- Docker Compose is intended for a single local machine. It does not configure
  TLS, a reverse proxy, replicas, or a production orchestrator.
- The API runs on CPU inside Linux containers. Apple Silicon MPS acceleration is
  not available there, so generation is slower than on the host.
- Model and embedding downloads require internet access on first run. The
  Compose setup persists them in named volumes.
- The widget has no conversation memory across page reloads and sends one
  question at a time.
- No API latency, throughput, memory, or cold-start benchmark has been measured.

### Possible next steps

- Record and link the demo video (required).
- Add token-level streaming as an explicitly labelled untrusted draft.
- Add a shared rate-limit store and authentication if the service is hosted.
- Expand the evaluation datasets beyond the 20 answer and 40 retrieval
  questions and add semantic answer-quality scoring; current phrase matching
  is wording-sensitive.

---

## 15. Troubleshooting

| Symptom | Check |
|---|---|
| `/health` returns 503 | Ollama is running, `llama3.2:1b` is pulled, and the embedding index finished loading |
| Docker `api` is unhealthy | `docker compose logs -f api`; the E5 download or index build may still be running |
| `model-init` failed | `docker compose logs model-init`; check internet access and disk space |
| Port 8000 is in use | Stop the other process or change the published port in `docker-compose.yml` |
| Widget says the API is unavailable | The API is running on `127.0.0.1:8000` and `data-api-url` matches |
| CORS error in the browser | Add the page origin to `ASKZ_CORS_ORIGINS` |
| HTTP 429 | Wait for the rate-limit window or raise `ASKZ_CHAT_RATE_LIMIT` |
| Empty analytics page | Ask a question that produces a refusal or fallback first |
| 403 on `/admin` from Docker | Expected; use the `docker compose exec` command in Section 3 |
| `ModuleNotFoundError: askz` | Run the app with `PYTHONPATH=src`, or use `python -m pytest` for tests |
| Docker build stalls while installing torch | The Dockerfile uses the CPU-only wheel (about 171 MB on arm64) instead of the PyPI CUDA wheel. Run `docker compose build --progress=plain api` to see progress; `docker builder prune` clears a partial cache. |

### Hardware notes (Apple Silicon, 8 GB)

The design uses the existing small model and a single Ollama instance:

- `llama3.2:1b` is about 1.3 GB.
- `intfloat/multilingual-e5-small` is a small embedding model.
- Only one generation model runs at a time.
- Give Docker Desktop at least 6 GB of memory.
- The first image build and the first model download are the slowest steps.
- Inside Linux containers the model runs on CPU, not Apple MPS.

No paid service or hosted model API is used anywhere in this project.
