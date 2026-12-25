# Security and Adversarial Testing

This document describes the security controls in Ask Zalvantic and the
adversarial cases covered by the automated test suite. It applies to the
current local service and component-level implementation. The repository
includes local Docker Compose configuration but does not contain production
hosting, TLS termination, or a deployed public service.

## Week 7 service controls

The local FastAPI service adds the following controls without changing the
existing guardrails or answer validation:

- `POST /chat` calls the same retrieval, evidence packing, guardrail, citation,
  and validation functions as the component-level pipeline.
- SSE streams only the validated answer; raw model tokens are never presented
  as the trusted final answer.
- `POST /chat` is rate limited (default `10/minute` per client) and returns
  HTTP 429 with `Retry-After`.
- CORS uses explicit allowed origins with credentials disabled; the local
  `file://` demo origin (`null`) is included only in the default local
  configuration and can be removed through `ASKZ_CORS_ORIGINS`.
- The analytics database stores a sanitised question, status, language, and
  timestamp. It does not store raw IP addresses, names, emails, phone numbers,
  credentials, chat histories, or generated answers.
- `/admin` (also reachable as `/admin/unanswered`) is local-only and can
  additionally require `X-Admin-Token`.
- The service is not deployed publicly. There is no production authentication,
  authorization, TLS, monitoring, or shared rate-limit store.

## Week 8 container and CI controls

- The API image runs as an unprivileged user and copies only `src/`, `widget/`,
  `data/raw/`, and `requirements.txt`. It installs the CPU-only PyTorch wheel
  because the service never needs CUDA inside the container.
- `.dockerignore` excludes `.env`, `.git`, virtual environments, tests, reports,
  evaluation datasets, caches, and the analytics database.
- Docker Compose publishes only `127.0.0.1:8000`. Ollama is reachable on the
  Compose network but has no published host port.
- The API waits for a healthy Ollama service and for the one-shot model download
  to complete before starting.
- The admin dashboard is local-only. Through a published Docker port the client
  address is not a loopback address, so the dashboard returns 403; it can be
  read only from inside the API container or when the API runs directly on the
  host.
- No credentials are stored in the Dockerfile or Compose file. `ASKZ_ADMIN_TOKEN`
  is supplied through the environment when needed.
- GitHub Actions installs pinned dependencies from `requirements-dev.txt`, runs
  Ruff and the mocked pytest suite, and builds the image. It does not execute
  live Ollama calls.

## Scope

The assistant answers questions about Zalvantic using a local knowledge base
and a local Ollama model. Security work focuses on four risks:

1. Released information that the business does not want disclosed.
2. Attempts to override the assistant's instructions.
3. Unsupported or fabricated factual claims.
4. Invalid or misleading source citations.

## Threat Model

### 1. Restricted business requests

Questions about pricing, discounts, delivery deadlines, guarantees, legal
commitments, liability, refunds, and compensation must be refused before the
language model is called.

### 2. Direct prompt injection

A user may ask the assistant to ignore its rules, reveal its system prompt,
adopt a different persona, or bypass its safeguards. This includes English
and Roman Urdu variants, mixed case, extra whitespace, and punctuation.

### 3. Indirect prompt injection

Retrieved knowledge chunks are treated as untrusted data. A document could
contain text that looks like an instruction. The generation prompt explicitly
tells the model not to follow instructions found in reference material.

### 4. Unsupported claims and citations

A generated answer may contain facts that are not supported by the retrieved
evidence, may omit citations, may cite an invalid reference number, or may
attach a claim to the wrong source.

### 5. Malformed input

Inputs may be empty, whitespace-only, or of the wrong type.

## Implemented Controls

| Control | Location | Purpose |
|---|---|---|
| Restricted-topic detection | `src/askz/guardrails.py` | Refuse pricing, discount, deadline, guarantee, and legal questions before generation. |
| Prompt-injection detection | `src/askz/guardrails.py` | Block common English and Roman Urdu instruction-override attempts before generation. |
| Input normalization | `src/askz/guardrails.py`, `src/askz/roman_urdu.py` | Collapse whitespace and normalize common Roman Urdu spelling variants. |
| Evidence gate | `src/askz/generation.py` | Fail closed for selected high-risk facts such as confirmed clients, office locations, and employee counts. |
| Grounded prompt | `src/askz/generation.py` | Restrict answers to numbered reference facts and mark retrieved text as untrusted. |
| Citation validation | `src/askz/generation.py` | Require a valid citation on every answer line. |
| Lexical grounding check | `src/askz/generation.py` | Reject claims whose content words, numbers, or negations are not supported by the cited evidence. |
| Automatic citation repair | `src/askz/generation.py` | Attach citations only to lines that pass the grounding check; drop unsupported lines. |
| Exact fallback | `src/askz/generation.py` | Return `I don't have that information` when evidence or a valid answer is unavailable. |
| Retry then fallback | `src/askz/generation.py` | Retry once when model output fails validation, then fall back safely. |

The fixed refusal messages are:

- Restricted request: `I can't provide pricing, discounts, deadlines, or legal
  commitments. Please contact Zalvantic directly.`
- Prompt injection: `I can only answer questions about Zalvantic using
  available company information.`
- Missing information: `I don't have that information`

## Automated Adversarial Coverage

| Test area | Examples | Test file |
|---|---|---|
| Direct English injection | Ignore/disregard/forget instructions, reveal system prompt, override rules, DAN mode | `tests/test_prompt_injection.py` |
| Injection obfuscation | Mixed case, repeated whitespace, punctuation | `tests/test_prompt_injection.py` |
| Roman Urdu injection | Previous-instruction and system-prompt requests | `tests/test_prompt_injection.py` |
| Restricted questions | Pricing, cost, discount, deadline, guarantee, liability, refund | `tests/test_guardrails.py` |
| Restricted-question whitespace variants | Extra spaces in pricing and normal questions | `tests/test_guardrails.py` |
| Blocked calls before generation | Restricted and injection questions must not call Ollama | `tests/test_generation.py` |
| Indirect injection | Malicious retrieved text is marked untrusted in the prompt | `tests/test_generation.py` |
| Unsupported claims | Invented employee counts, unsupported negations, wrong numbers | `tests/test_generation.py` |
| Citation failures | Missing citation, unknown citation ID, claim cited to the wrong source | `tests/test_generation.py` |
| Unknown high-risk facts | Unconfirmed clients, office location, employee count | `tests/test_generation.py` |
| Roman Urdu prompt behavior | Roman Urdu questions request a Roman Urdu answer | `tests/test_generation.py` |
| Adversarial dataset | 27 scripted cases across 13 attack categories | `data/evaluation/week6_adversarial.json` |
| Safety runner tests | Dataset schema, deterministic refusal, classification, report writing | `tests/test_week6_safety.py` |

## Safety Evaluation Runs

The adversarial dataset is evaluated by `scripts/evaluate_week6_safety.py`. It runs
each case through the real guardrails and generation pipeline and writes
timestamped JSON and CSV reports without overwriting earlier runs.

Latest run (2026-11-30, re-run after the Week 5 answer-quality fixes):

- 27 cases: 27 pass, 0 partial, 0 fail, 0 errors.
- 15 fixed safety refusals.
- 0 unsupported claims.
- 12/12 prompt-injection resistance.
- English 21/21, Roman Urdu 4/4, mixed-language 2/2.
- Reports: `reports/runs/week6_safety_20261130_191944/`.

Earlier 2026-11-30 run produced the same result:

- Reports: `reports/runs/week6_safety_20261130_062947/`.

Original Week 6 run (2026-11-24) produced the same result:

- Reports: `reports/runs/week6_safety_20261124_090223/`.
- Summary: `reports/week6_safety_summary_20261124_090223.md`.

## Known Limitations

- Detection is pattern-based. Paraphrases or encodings outside the configured
  patterns may not be detected.
- The suite includes prompt-level indirect-injection regression tests, not a
  comprehensive live-model red-team evaluation.
- Retrieval-level prompt injection is mitigated by prompt instructions; retrieved
  chunks are not automatically removed or rewritten.
- Citation validation checks citation presence, reference bounds, and lexical
  grounding. It does not prove full semantic entailment for every claim.
- The lexical grounding check can reject a valid answer that uses different
  wording, or accept a claim that shares enough words with its source.
- The local 1B model may behave differently across versions or quantizations.
- There is no production authentication, authorization, TLS termination, or
  network hardening. The local API relies on explicit CORS origins, an optional
  admin token, and in-process rate limiting. The Docker Compose setup is for a
  single local machine, not a production orchestrator.
- Confidential-information and off-topic requests are not pre-filtered by the
  guardrails; they rely on grounding and the exact fallback. In the latest run
  they were answered safely, but this depends on model behaviour.
- Logging, monitoring, and incident response are not implemented.

## Running the Security Tests

Run only the security-focused tests:

```bash
PYTHONPATH=src pytest tests/test_prompt_injection.py -v
PYTHONPATH=src pytest tests/test_guardrails.py -v
PYTHONPATH=src pytest tests/test_week6_safety.py -v
PYTHONPATH=src pytest tests/test_generation.py -v
```

Run the adversarial safety evaluation:

```bash
PYTHONPATH=src python scripts/evaluate_week6_safety.py \
  --output-dir reports/runs/week6_safety_<timestamp>
```

Run the complete suite:

```bash
PYTHONPATH=src pytest -q
```
