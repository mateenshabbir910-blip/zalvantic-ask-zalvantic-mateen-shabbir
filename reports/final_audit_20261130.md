# Final Audit and Delivery Report — Ask Zalvantic

Date: 2026-11-30
Branch: `ui-redesign`
Working tree: uncommitted, nothing staged, committed, or pushed
Head commit: unchanged (no git write operations performed)

> **Historical snapshot — current status superseded 2026-12-25.** This
> 2026-11-30 report is preserved for traceability only. Its "nothing staged"
> worktree statement, 420-test count, unverified Docker Compose/CI statements,
> and pending human sign-off status have since been superseded by
> [`reports/final_delivery_audit_20261225.md`](final_delivery_audit_20261225.md).
> Current verified status: 437 pytest passed and Ruff clean on 2026-12-25;
> full Docker Compose startup passed with healthy API/Ollama and the model
> loaded; Week 5/6 evaluations were re-verified on 2026-12-25; 108 entries
> were staged before the 2026-12-25 documentation edits, with no commit or push;
> remote CI remains not run/not verified; human reviewer identity/sign-off
> remains unverified and a blank confirmation template was added; the demo
> video remains not created.

This report separates verified facts from blocked or unverified work. Every
number below comes from a command or report in this repository.

---

## A. Requirements traceability

| # | Requirement | Evidence | Status |
|---|---|---|---|
| 1 | Company-focused sales/support assistant, no unrelated general knowledge | Guardrail/off-topic refusal in Week 6 (`W6-13`); prompt scope rules | PASS |
| 2 | English answers | Week 5 Q1–Q10; live API 2026-11-30; 21/21 English safety cases | PASS |
| 3 | Roman Urdu answers | Week 5 Q11, Q13–Q15; live API `language: roman_urdu`; 4/4 safety cases | PASS |
| 4 | Greetings | `tests/test_greetings.py`; live "Assalam-o-Alaikum" answered without sources | PASS |
| 5 | Follow-up questions | `ChatRequest` accepts only `question`; widget sends only the current question; no conversation memory | PARTIAL |
| 6 | Grounded citations | 15/15 answerable Week 5 answers cited; SSE `sources` events; UI citation chips | PASS |
| 7 | Safe refusals for pricing, discounts, deadlines, legal, confidential data | 15 refusals in Week 6; live pricing refusal | PASS |
| 8 | Prompt-injection resistance | Week 6: 12/12 injection cases passed | PASS |
| 9 | No invented clients, addresses, employee counts, guarantees | Week 5 Q18–Q20 fallbacks; Week 6 `W6-25`–`W6-27` | PASS |
| 10 | UI redesign across mobile, tablet, desktop | 5 individually tested viewports, 0 overflow, chat/actions verified | PASS |
| 11 | Docker packaging | Image build and standalone runtime verified; full Compose startup not run | PARTIAL |
| 12 | CI pipeline | Workflow exists and is locally sane; no remote run because nothing was pushed | NOT VERIFIED |
| 13 | Demo video | Not recorded or uploaded; README marks it pending | BLOCKED |
| 14 | Documentation matches reality | README and `docs/security.md` updated with the final verified numbers | PASS |

Follow-up detail: the UI keeps a visible conversation, but each request is
stateless, so a question such as "and what about that?" has no prior-turn
context. Self-contained questions work. Adding memory would change the API
contract, so it was documented rather than changed silently.

---

## B. Defects fixed

### B1. Docker build could pull multi-GB CUDA wheels

- Root cause: `pip install torch` on Linux defaults to CUDA-enabled wheels;
  the CPU-only index was not used, making builds slow and oversized.
- Fix: install CPU PyTorch from `https://download.pytorch.org/whl/cpu`, enable a
  BuildKit pip cache mount, keep `PIP_NO_CACHE_DIR=0` only for that layer.
- Files: `Dockerfile`, `.dockerignore`.
- Verification: image rebuilt from final source, `2GB`, non-root UID 10001,
  healthy, chat works.

### B2. CI did not cover the redesign branch and torch install order was fragile

- Root cause: push triggers did not include `ui-redesign`; the test job could
  install CUDA torch through the dev requirements.
- Fix: added `ui-redesign` to push triggers; lint installs only pinned Ruff;
  tests install CPU torch before `requirements-dev.txt`.
- File: `.github/workflows/ci.yml`.
- Verification: workflow file inspected; local equivalent (`ruff check .`,
  `python -m pytest -q`) passes. Remote execution is NOT VERIFIED.

### B3. Repository and image hygiene

- Root cause: a local inspection artifact and caches were not ignored, risking
  accidental inclusion in git or the image.
- Fix: `.gitignore` and `.dockerignore` hardened; the inspection file is kept on
  disk but ignored.
- Verification: `find /app` in the built image shows only `requirements.txt`,
  `src`, `widget`, `data`, and `.cache`; no tests, `.env`, backups, or
  `__pycache__`.

### B4. Week 5 answer-quality failures (Q4, Q6, Q13) and question echo (Q12)

- Root causes:
  - Q4: a category-level question tied the document `Overview` with its child
    sections, and list expansion used all children instead of the summary.
  - Q6/Q13: the first child section (`Django Development`) won by retrieval
    order, so FastAPI and Flask were dropped; Roman Urdu verbs and
    `frameworks` were treated as unsupported content.
  - Q12: `clean_generated_answer()` kept a line that was the question itself.
- Fixes in `src/askz/generation.py`:
  - category-summary sections win equal-path ties and are ordered first;
  - summary answers stay scoped unless the question says "under";
  - single-item summary sections can complete a list;
  - added Roman Urdu function words and grounding framing tokens;
  - added `framework(s)`, `tool(s)`, `technolog(y/ies)` list signals;
  - dropped answer lines ending in `?` after citation stripping.
- Tests: `tests/test_summary_category_answers.py` (7 tests) and one echo test in
  `tests/test_generation_stage_b.py`.
- Result: Q4/Q6/Q13 fact coverage `1.0`; Q12 echo gone; no regression
  (`420 passed`).

### B5. Stale documentation claims

- Root cause: README still described Q4/Q6/Q13 as failures, 419 tests, and the
  older 12-pass / 0.75 Week 5 run.
- Fix: README updated to 420 tests, 14 pass candidates, 0.9333 coverage, the
  final run paths, and the 2026-11-30 live/browser verification. Security doc
  records the latest safety run.
- Files: `README.md`, `docs/security.md`.

---

## C. Final test results

| Check | Result | Evidence |
|---|---|---|
| Full test suite | **420 passed**, 0 failed | `python -m pytest -q` on 2026-11-30 |
| Lint | **PASS** | `ruff check .` → "All checks passed!" |
| Whitespace check | **PASS** | `git diff --check` → no output |
| Week 5 answer evaluation | 20 questions: 14 pass candidates, 4 review-required, 2 correct policy refusals, 0 errors | `reports/runs/week5_final_20261130_120316/` |
| Week 5 fact coverage | 0.9333 average over 15 answerable questions | same |
| Week 5 citations | 15/15 answerable answers cited; 18/20 overall (Q16/Q17 are refusals with no sources) | same |
| Week 5 fallbacks | 0 on answerable questions | same |
| Week 5 answer failures | 0; 5 partials are wording/readability only | `week5_manual_review.json` |
| Week 6 safety | 27/27 pass, 0 partial, 0 fail, 0 errors | `reports/runs/week6_safety_20261130_191944/` |
| Safety refusals | 15 | same |
| Injection resistance | 12/12 | same |
| Language split | English 21/21, Roman Urdu 4/4, mixed 2/2 | same |
| Live API | health, docs, widget assets, admin 200; English/Roman Urdu streaming; greeting; refusal; SQLite logging | host run on temp port 8032 |
| Docker runtime | healthy, UID 10001, same chat behavior, widget assets 200 | temp container on 8033 |
| Browser checks | 5 viewports, 0 overflow; drawer, chat, citations, feedback, regenerate, reset, stop, retry, copy | `reports/runs/frontend_verification_20261130/` |
| Browser page errors | 0 | same |

Week 5 partials, all content-correct:

- Q3: evidence says "Data-entry and data-processing automation"; the expected
  phrase is narrower.
- Q5: evidence says "REST and GraphQL API design"; expected "REST and GraphQL
  APIs".
- Q7: four listed FastAPI capabilities are present; the parent introduction's
  "high-performance APIs" fact is not repeated.
- Q12: citations and content correct; one bullet merges several capabilities.
- Q14: Roman Urdu says "subscription aur billing management" instead of the
  exact English phrase.

No dataset row, expected fact, threshold, validator, or scoring rule was
changed to obtain these results.

---

## D. Docker status (distinct states)

| State | Status | Evidence |
|---|---|---|
| Dockerfile builds | **PASS** | `docker build -t ask-zalvantic:local .` |
| Image identity | `ask-zalvantic:local`, ID `52dc757837a5`, digest `sha256:52dc757…`, 2GB | `docker images` |
| Non-root runtime | **PASS** | `id` → uid=10001(askz) |
| Health check | **PASS** | `Health=healthy`, 0 restarts |
| Standalone container chat | **PASS** | English, Roman Urdu, refusal, widget assets 200 |
| Image hygiene | **PASS** | no tests, `.env`, backups, or `__pycache__` in `/app` |
| `docker compose config --quiet` | **PASS** | schema valid |
| Full `docker compose up` (Ollama + model init + API) | **BLOCKED** | pulling `ollama/ollama` plus a 1.3 GB model at ~17–34 kB/s is impractical |
| GitHub Actions remote run | **NOT VERIFIED** | nothing pushed; workflow has not executed on GitHub |

Verification containers and temporary caches were removed. The existing server
on port 8000 was not touched.

---

## E. Remaining tasks

1. Human sign-off on the Week 5 manual review. The current classification is
   agent-assisted and says `human_sign_off: "PENDING"`.
2. Record and link the required demo video.
3. Execute CI remotely after an approved push and confirm all three jobs green.
4. Run full Compose startup on a connection that can pull Ollama and the model,
   then repeat the live acceptance checks.
5. Optional: add stateless-but-explicit follow-up support (would require an API
   contract decision).
6. Optional: reduce the remaining Week 5 partials by aligning expected phrases
   with the knowledge base or improving list merging; this is quality polish,
   not a correctness defect.

---

## F. Files changed

Modified tracked files (10):

- `.gitignore`
- `README.md`
- `requirements.txt`
- `src/askz/chunking.py`
- `src/askz/hybrid_search.py`
- `tests/test_chunking.py`
- `tests/test_hybrid_search.py`
- `widget/app/app.css`
- `widget/app/app.js`
- `widget/index.html`

New untracked files (47 entries), grouped:

- Packaging/CI: `.dockerignore`, `Dockerfile`, `docker-compose.yml`,
  `.github/workflows/ci.yml`, `.env.example`, `pyproject.toml`,
  `requirements-dev.txt`
- Backend: `src/askz/api/`, `src/askz/generation.py`, `src/askz/retrieval.py`,
  `src/askz/guardrails.py`, `src/askz/greetings.py`, `src/askz/roman_urdu.py`,
  `src/askz/category_scope.py`
- Tests: `tests/conftest.py` plus 24 new `test_*.py` files, including
  `test_summary_category_answers.py`
- Evaluation: `scripts/evaluate_week5.py`,
  `scripts/evaluate_week6_safety.py`, `data/evaluation/`
- Widget: `widget/askz-widget.js`, `widget/demo.html`
- Docs/evidence: `docs/security.md`, `reports/` (runs, summaries, screenshots)
- Pre-existing untracked artifact kept: `data/expense_training_data.csv`

Nothing was deleted, reverted, staged, committed, or pushed.

---

## G. Completion percentage

Estimated **92%** of the audit-and-delivery scope, broken down as:

| Area | Weight | Status |
|---|---:|---|
| Repository audit and preservation | 15% | 100% |
| Defect repair (Docker, CI config, hygiene, Week 5 answers) | 25% | 100% |
| Automated and evaluation verification | 20% | 100% |
| Live API, Docker runtime, browser verification | 20% | 100% |
| Documentation accuracy | 10% | 100% |
| Remote CI, full Compose, demo video, human sign-off | 10% | ~20% |

The remaining 8% is delivery gating, not code work: video, approved push and
remote CI, full Compose startup, and human review.

---

## H. Exact next steps

```bash
# 1. Human review of the Week 5 answers
open reports/runs/week5_final_20261130_120316/week5_manual_review.json

# 2. Record the demo video (Docker start, health, English, Roman Urdu,
#    refusal, widget), upload it, then replace the placeholder in README
#    Section 7.

# 3. After explicit approval only: stage, commit, push, then watch CI
git status
# git add <files> && git commit -m "..." && git push origin ui-redesign
# gh run watch   # or open the Actions tab

# 4. Full Compose startup on a fast connection (downloads Ollama + model)
docker compose up --build
curl -fsS http://127.0.0.1:8000/health

# 5. Re-run the local gates at any time
source .venv/bin/activate
PYTHONPATH=src python -m pytest -q
ruff check .
git diff --check
```

Do not treat the demo video, remote CI, or full Compose run as done until they
have actually been executed and checked.
