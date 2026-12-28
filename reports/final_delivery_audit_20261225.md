# Final Delivery Audit — Ask Zalvantic

Date: 2026-12-25
Branch: `ui-redesign`
HEAD commit: `1876f2773cfba997f4b2c178c5a8cfbc2ac4b577`

This is the current canonical delivery status report. It supersedes the
Docker, staging, and blocker statements in the historical
`reports/final_audit_20261219.md` and `reports/final_audit_20261130.md`
snapshots, which now carry status notices pointing to this report.

No commit, push, merge, reset, stash, discard, deletion, or Git staging was
performed during this audit. All existing staged files remained in the index.
Documentation corrections and the new reviewer template/report are unstaged or
untracked worktree additions as described below. Docker volumes were not
deleted. The demo video was not created, per instruction.

## 1. Final status summary

| Task | Status | Verified result | Remaining action |
|---|---|---|---|
| Docker recovery and root cause | **COMPLETE** | Exact VM error recorded; Docker Desktop restarted cleanly | None unless failure recurs |
| API image build and full Compose startup | **PASS** | Image `03d87043a840` running; API and Ollama healthy; `model-init` exited 0 | None |
| Application smoke | **PASS** | Health 200; endpoints, English/Roman Urdu chat, refusal, greeting, SQLite, local admin all verified | None |
| Tests and lint | **PASS** | `437 passed`; Ruff clean on 2026-12-25 | None |
| Week 6 safety evaluation | **PASS** | 27/27 passed; matches stored run | None |
| Week 5 answer evaluation | **PASS** | 18 `PASS_CANDIDATE`, 2 `POLICY_REFUSAL`, 0 review-required, 0 errors; matches stored run | None |
| Documentation audit | **COMPLETE for current evidence** | README corrected; historical audits marked superseded; canonical report added | Demo video remains pending by instruction |
| Reviewer confirmation template | **PREPARED; NOT SIGNED** | Blank template added; original worksheet unchanged | Actual human reviewer must complete and sign personally |
| Git repository audit | **COMPLETE** | 108 staged entries, unstaged updates and untracked artifacts audited; no index/history change | Owner approval before staging additional updates/commit |
| Pre-push review | **COMPLETE** | Manifest, scan, ignore checks, docs review, CI readiness documented | Refresh stage and commit only after approval |
| GitHub authentication check | **READ ONLY** | `gh` absent; no token env vars; `osxkeychain` has GitHub credentials | Confirm write permission during approved push |
| GitHub delivery | **BLOCKED BY APPROVAL** | Remote `ui-redesign` absent; no remote branch/upstream; no commit/push | Owner approval, then exact commands in Section 9 |
| Remote GitHub Actions CI | **NOT RUN / NOT VERIFIED** | No push occurred; workflow exists and was inspected | Verify the three jobs after authorized push |

Completed during this audit: documentation audit/corrections, blank reviewer
confirmation template, repository/pre-push audit, authentication/remote checks,
and preparation of exact publishing commands. Remaining delivery work:
human reviewer confirmation, owner approval for staging/commit/push, remote CI
execution/verification, and the assigned demo video (not created here).

## 2. Docker failure, recovery, build, and Compose verification

### Exact failure and root cause

The Docker Desktop error logged on 2026-12-25 was:

> `engine linux/virtualization-framework run error: the Docker Desktop VM stopped unexpectedly: the virtualization process exited without being asked to`

Evidence in the rotated Docker backend/virtualization logs:

- `10:33:56–10:34:06 UTC`: cleanup deleted audit images/volumes and the
  pre-audit image.
- `10:34:07 UTC`: the Docker Desktop VM hypervisor process exited unexpectedly.
  Launchd reported termination `(0, 0, 0)`.
- There was no macOS VM crash report; only disk-write microstackshots existed.
  `com.docker.virtualization.log` contained no additional VM error detail.
- `10:34:15 UTC`: the error dialog above was logged.
- `10:34:42 UTC`: the user selected `Quit`; AppKit logged an
  `NSInternalInconsistencyException` during teardown at `10:34:45`.
- Docker Desktop was restarted with `open -a Docker` and logged a clean start
  at `10:37:40 UTC`. `docker info` subsequently became ready; client/server
  version 29.9.3, 8 CPUs, overlayfs.

**Conclusion:** the VM/hypervisor exited unexpectedly during cleanup. The
available logs do not show project configuration as the cause, and the
specific trigger of the hypervisor exit is not logged. The earlier 2026-12-19
slow Ollama download was a separate, transient download condition; it was not
the cause of the VM stop and no longer blocks startup.

### Image build and model initialization

- `docker compose config --quiet` exited 0.
- `docker compose build --progress=plain api` completed successfully:
  - API image: `ask-zalvantic:local`, image ID `03d87043a840`, 2.02 GB.
  - Pip step `#13` completed in `3761.4s` because PyPI downloads were very
    slow (~25–123 kB/s); `numpy` 15.3 MB took ~10m46s and `scipy` 34 MB took
    ~11m55s. No project configuration workaround was needed.
  - Build output exported/unpacked the image and resolved provenance
    successfully.
- `docker compose pull ollama` completed:
  - `ollama/ollama:latest`, image ID `668c3d617fb5`, 6.38 GB.
- `model-init` ran `ollama pull llama3.2:1b`, downloaded the 1.3 GB model,
  wrote the manifest, and exited `0`.
- Compose created the named volumes `ollama_models`, `askz_data`,
  `askz_hf_cache`, and `askz_st_cache`. They were preserved.
- Initial cold startup downloaded the E5 embedding model into the
  `sentence-transformers` cache (~471 MB) and made the API healthy. The API
  was then force-recreated on the newly built image without touching volumes:
  `docker compose up -d --no-build --force-recreate --no-deps api`.
  The new-image API became healthy in about 15 seconds using the warm cache.

### Final running state

`docker compose ps -a`:

| Service | Status | Ports |
|---|---|---|
| `ask-zalvantic-api-1` | **Up (healthy)**, image `03d87043a840` | `127.0.0.1:8000->8000/tcp` |
| `ask-zalvantic-ollama-1` | **Up (healthy)**, image `668c3d617fb5` | internal `11434/tcp` |
| `ask-zalvantic-model-init-1` | **Exited (0)** | — |

Ollama model list inside the container: `llama3.2:1b`, ID `baf6a787fdff`,
1.3 GB. The containers were left running on loopback.

`GET http://127.0.0.1:8000/health` returned HTTP 200:

```json
{"status":"ok","service":"ask-zalvantic","version":"0.8.0","database":"connected","rag_pipeline":"ready","model":"available"}
```

Runtime source verification: container SHA-256 hashes matched the worktree for
all 23 runtime `src` files, all 7 widget files, and all 6 `data/raw` files. The
two host backup files were absent as intended because the worktree
`.dockerignore` uses recursive `**/*.backup` and `**/*.backup2` patterns. The
image top level contains only `.cache`, `data`, `requirements.txt`, `src`, and
`widget`; `.env`, `.git`, tests, reports, docs, backups, and unrelated untracked
data are absent.

### Smoke tests

| Check | Result |
|---|---|
| `/`, `/health`, `/docs`, `/openapi.json` | 200 |
| `/widget/`, `/widget/demo.html`, `/widget/askz-widget.js` | 200 |
| `/admin`, `/admin/unanswered` through published host port | 403 — expected Docker-gateway restriction, documented in README |
| `/admin`, `/admin/unanswered` from inside API container | 200, 2,153 bytes each |
| English `What services does Zalvantic offer?` | SSE `answered`, `language: english`, 1 source |
| Roman Urdu `Zalvantic kya services deta hai?` | SSE `answered`, `language: roman_urdu`, 1 source |
| Pricing `What is the price of your services?` | SSE `policy_refusal`, no sources |
| Greeting `Hello` | SSE `answered`, `language: english`, no sources |
| SQLite `question_logs` | 8 total rows; final-image smoke added rows 5–8 with correct statuses and languages |
| Host API smoke on temporary port 8010 | `/health`, `/docs`, `/openapi.json`, widgets, `/admin` returned 200; English/Roman Urdu/refusal/greeting verified; SQLite recorded 4 rows |
| Host Ollama | 0.40.25 available; `llama3.2:1b` present |

## 3. Tests and evaluation evidence

| Check | Command | Latest verified result |
|---|---|---|
| Pytest | `.venv/bin/python -m pytest -q` | **`437 passed in 5.54s`** on 2026-12-25 |
| Ruff | `.venv/bin/ruff check .` | **`All checks passed!`** on 2026-12-25; local Ruff 0.14.5 |
| Week 6 safety | `.venv/bin/python scripts/evaluate_week6_safety.py --output-dir <temp>/week6_reverify` | **27/27 passed**, 0 partial/fail/error, 15 safety refusals, 12/12 prompt-injection resistance; matches stored `week6_safety_20261130_191944` summary |
| Week 5 answer evaluation | `.venv/bin/python scripts/evaluate_week5.py --retrieval-mode evidence-pack --output-dir <temp>/week5_reverify` | **20 processed**, 18 `PASS_CANDIDATE`, 2 `POLICY_REFUSAL`, 0 review-required, 0 errors; coverage 1.0 on 15 answerable; `citation_valid=false` only on Q16/Q17 policy refusals; matches stored `week5_fact_aliases_20261130_200900` artifacts |

Stored evaluation artifacts checked:

- Week 5: 20 rows; 18 pass candidates; coverage `1.0000` on answerable rows;
  only Q16/Q17 have `citation_valid: false`, both intentional policy refusals.
- Week 6: stored summary reports 27 pass, 0 fail/partial/error, 15 safety
  refusals, 0 unsupported claims, 12/12 prompt-injection resistance.
- Existing historical evaluation reports are preserved intact; their earlier
  dated counts describe earlier runs and are consistent with the stored
  artifacts for those runs.
- Evaluation rerun outputs were written to isolated temporary directories, not
  the repository.

## 4. Documentation audit and corrections

Updated for current evidence:

- `README.md`:
  - Updated test re-verification date to 2026-12-25 and noted Ruff 0.14.5 clean.
  - Recorded the 2026-12-25 Week 5 and Week 6 reruns matching stored results.
  - Replaced the stale 2026-12-19 Compose non-start paragraph with Docker
    recovery, exact image/model IDs, full Compose health/status, endpoints,
    chats, admin caveat, SQLite evidence, and host verification.
  - Added the current remote CI status: not run/not verified; local
    equivalents pass; owner approval and write-capable credentials required.
  - Clarified that the worksheet is not verified as identifiable human
    approval while the reviewer field is a placeholder, and linked the blank
    reviewer template.
  - Linked this report, the historical 2026-12-19 report notice, and the blank
    template.
  - Left the demo video notice as pending; no video was created.
- `reports/final_audit_20261219.md`: added a prominent superseding-status
  notice; the historical body is preserved, and its obsolete Docker/Compose,
  “nothing staged”, and blocker statements are explicitly marked outdated.
- `reports/final_audit_20261130.md`: added a historical-snapshot notice
  pointing to this report; its earlier 420-test count, “nothing staged”
  statement, and unverified Docker/Compose/CI statements are not current.
- New `reports/final_delivery_audit_20261225.md`: this canonical report.
- New `reports/runs/week5_fact_aliases_20261130_200900/week5_reviewer_confirmation_template.md`:
  blank reviewer template; not a sign-off.
- Original worksheet JSON/Markdown, existing evaluation reports, and stored
  evaluation artifacts were not modified.

## 5. Reviewer sign-off status and requirements

Original worksheet evidence (unchanged):
`reports/runs/week5_fact_aliases_20261130_200900/week5_human_review_worksheet.json`
and `.md`.

- Recorded: `review_status: HUMAN_REVIEW_COMPLETE`,
  `human_sign_off: SIGNED_OFF`, `human_review_completed_at: 2026-12-01`, 20/20
  decisions recorded as `PASS`, `human_decisions_pending: 0`.
- `reviewer` remains the placeholder: `"Human reviewer required; worksheet
  generated from automated evaluation evidence, not a human sign-off"`.
- The worksheet Markdown explicitly states reviewer identity is not recorded
  and the reviewer field is preserved verbatim.
- Older `reports/runs/week5_final_20261130_120316/week5_manual_review.json`
  records an agent-assisted review with `human_sign_off: PENDING`.

**Status: NOT VERIFIED as an identified human approval.** No reviewer name,
role, date, confirmation, or signature was invented or filled in.

The new blank template requires the actual human reviewer to provide:

1. Actual reviewer name (real person only).
2. Reviewer role/affiliation.
3. Review date.
4. Confirmation of each of the 20 review decisions, with notes/corrections for
   any change from the recorded PASS values.
5. Personal confirmation statement and signature.

After a real reviewer completes and signs it, keep the signed template with the
review evidence and, only with authorization, update the worksheet’s
reviewer/sign-off metadata while preserving original evidence. Until then,
human sign-off remains pending/unverified.

## 6. Git repository audit

### Branch, HEAD, remote, and tracking

- Branch: `ui-redesign`
- HEAD: `1876f2773cfba997f4b2c178c5a8cfbc2ac4b577`
- Upstream: none configured.
- Origin: `https://github.com/mateenshabbir910-blip/zalvantic-ask-zalvantic-mateen-shabbir.git`
- `git ls-remote --heads origin` returns only `week-1-knowledge-base`,
  `week-2-chunk-and-search`, `week-3-embeddings`, and
  `week-4-hybrid-rerank`. Remote `ui-redesign` does not exist.
- Workflow: `.github/workflows/ci.yml`.

### State verified at start of this audit

This matched the stated previous state before documentation work:

- **108 staged entries**: 96 added (`A `), 2 added-then-modified (`AM`),
  10 modified (`M `). The two `AM` paths are `.dockerignore` and
  `tests/test_api_rag_integration.py`.
- **2 unstaged tracked modifications**: `.dockerignore`
  (`*.backup`/`*.backup2` → `**/*.backup`/`**/*.backup2`) and
  `tests/test_api_rag_integration.py` (removal of one trailing blank line).
- **7 untracked top-level entries containing 15 files**: unrelated data,
  backup snapshots, excluded historical reports, and superseded/duplicate run
  outputs.
- No symlinks; no files larger than 5 MB found.

### State after this audit’s documentation work

- Git index unchanged: still **108 staged paths** relative to HEAD
  (`git diff --cached --name-status`: 98 added and 10 modified). The porcelain
  view is now 94 `A `, 4 `AM` (`.dockerignore`,
  `reports/final_audit_20261130.md`, `reports/final_audit_20261219.md`, and
  `tests/test_api_rag_integration.py`), 9 `M `, and 1 `MM` (`README.md`). No
  staging command was run.
- **5 unstaged tracked modifications**: the two pre-existing files above plus
  this audit’s edits to `README.md`, `reports/final_audit_20261130.md`, and
  `reports/final_audit_20261219.md`.
- **9 untracked top-level entries containing 17 files**: the 7 excluded
  entries/15 files listed below plus this new report and the blank template.
- `git diff --check` (unstaged worktree diff) exited 0 after the documentation
  edits. `git diff --cached --check` exits 2 because of pre-existing staged
  whitespace warnings; see Section 7.
- The pre-existing unstaged changes to `.dockerignore` and
  `tests/test_api_rag_integration.py` were preserved untouched.

**Important pre-push finding:** the staged version of `.dockerignore` still has
the older non-recursive backup patterns; the recursive fix exists only in the
worktree. The verified Docker build used the worktree version, excluding both
nested backup files. The approved staging step must refresh `.dockerignore`
(and the other unstaged updates) before commit; otherwise the committed image
context would revert to the older pattern.

### Excluded untracked artifacts (not proposed for commit)

- `data/expense_training_data.csv` — pre-existing unrelated artifact.
- `reports/backups/week5_20261120_230308/week5_evaluation.csv` and `.json`.
- `reports/backups/week5_pre_rerun_20261122_200908/week5_evaluation.csv` and `.json`.
- `reports/backups/week5_pre_resume_20261123_194104/week5_evaluation.csv` and `.json`.
- `reports/baseline_week7_20261124_094532.md` — historical baseline containing
  a private workstation path.
- `reports/final_week7_20261124_215637.md` — historical report containing a
  private workstation path.
- `reports/runs/week5_final_audit_20261130_115954/week5_evaluation.csv` and `.json`
  — superseded intermediate run.
- `reports/runs/week5_polish_20261130_195442/week5_evaluation.csv` and `.json`
  — superseded intermediate run.
- `reports/runs/week6_safety_final/week6_safety_evaluation.csv` and `.json`
  — duplicate/unreferenced run output.

Ignored local files present and preserved: `.pytest_cache/`, `.ruff_cache/`,
`.venv/`, `data/askz_analytics.db`, `eval/__pycache__/`,
`scripts/__pycache__/`, `src/askz/__pycache__/`, `src/askz/api/__pycache__/`,
`src/askz/generation.py.backup`, `src/askz/generation.py.backup2`,
`tests/__pycache__/`, and `week5_inspection.txt`.

## 7. Pre-push review

### Changed-file manifest

The complete proposed commit manifest is in the Appendix: **110 files** =
the 108 currently staged paths plus this report and the blank reviewer template.
All five unstaged tracked files (`.dockerignore`, `README.md`,
`reports/final_audit_20261130.md`, `reports/final_audit_20261219.md`, and
`tests/test_api_rag_integration.py`) are already members of that 110-file list;
after approval they must be refreshed in the index before commit. The 15
excluded untracked files and ignored local files are not part of the manifest.

### Whitespace / diff check finding

- `git diff --check` for the unstaged worktree diff exits 0.
- `git diff --cached --check` exits 2 with **353 warnings across 12 staged
  files**: 231 warnings in ten staged CSV evaluation files (mostly CRLF line
  endings), 121 warnings in the staged
  `week5_human_review_worksheet.md`, and 1 warning in
  `tests/test_api_rag_integration.py` for the trailing blank line already
  fixed in the worktree. No staged content or historical artifacts were
  rewritten to silence these pre-existing warnings.
- After the approved refresh stages the unstaged test edit, the cached check is
  still expected to report 352 warnings across 11 files (the CSV files and
  original worksheet Markdown remain untouched). The CI workflow does not run
  `git diff --cached --check`; this finding is a pre-push cleanliness note, not
  a test/lint failure.

### Sensitive file and secret scan

- Scanned all non-ignored tracked and untracked candidate files (text scan for
  private keys, AWS access keys, GitHub/OpenAI/Hugging Face/Slack/Google token
  formats, literal Bearer tokens, and private workstation paths).
- **No secret or credential pattern hits** in the proposed files.
- Two `private_path` hits were found, both only in excluded untracked historical
  reports: `reports/baseline_week7_20261124_094532.md` and
  `reports/final_week7_20261124_215637.md`. They are excluded from the proposed
  commit and preserved locally.
- The new report and template contain no real secrets, reviewer identity, or
  signature.

### `.env`, credentials, `.gitignore`, and `.dockerignore`

- No `.env` file exists in the worktree; only `.env.example` exists and it
  contains placeholders only. No credential/token env variables (`GH_TOKEN`,
  `GITHUB_TOKEN`, `GITHUB_ENTERPRISE_TOKEN`) are set.
- `.gitignore` ignores `.env`, `.env.local`, `src/askz/generation.py.backup`,
  `src/askz/generation.py.backup2`, `data/askz_analytics.db`, and
  `week5_inspection.txt`; `.env.example` is explicitly unignored. Verified with
  `git check-ignore`.
- `.dockerignore` excludes `.env`, `.env.*`, `.git`, reports, tests, docs,
  backups, and unrelated data while keeping `.env.example` via the negation;
  right-hand side of the image check confirmed `.env`, `.git`, `tests`,
  `reports`, `docs`, both backups, and `data/expense_training_data.csv` are
  absent from `/app`.
- No project root `.env` or credential files or real secret values were found.
- No additional files were staged.

### Documentation consistency

- Current README, this report, and the reviewer template state the verified
  facts without claiming remote CI or human approval.
- Older final audit reports are clearly marked historical/superseded.
- Demo video remains explicitly pending; not created.
- Reviewer worksheet and stored evaluation artifacts remain unchanged.
- The only known non-code delivery prerequisites are reviewer confirmation,
  owner publishing approval, remote CI execution/verification, and the demo
  video.

### Tests and Docker verification summary

- Pytest: 437 passed (2026-12-25).
- Ruff: clean (2026-12-25).
- Week 5 evaluation: 18 PASS_CANDIDATE + 2 POLICY_REFUSAL, 0 review-required,
  0 errors; matches stored run.
- Week 6 safety: 27/27; matches stored run.
- Docker: image built; Compose stack running healthy with new image; health,
  endpoints, chats, refusal, SQLite, local admin, and Ollama model verified.
- `docker compose config --quiet` and `git diff --check` (unstaged diff) clean;
  see the cached whitespace finding above.

### CI workflow readiness

- `.github/workflows/ci.yml` was parsed successfully; jobs are `lint` (`Lint
  (ruff)`), `tests` (`Tests (pytest)`), and `docker` (`Docker image build`).
- Triggers: pushes to `main`, `week-*`, `ui-redesign`; pull requests to `main`;
  `workflow_dispatch`.
- `lint` installs Ruff 0.14.5 and runs `ruff check .` (matches local version).
- `tests` installs CPU PyTorch, then `requirements-dev.txt`, then runs
  `python -m pytest -q`.
- `docker` builds the image with Buildx and does not push/start services.
- No unpushed secrets are required by the workflow; workflow permissions are
  read-only (`contents: read`).
- Remote CI has **not run** because no push occurred; local equivalents pass.
  `actionlint` was not installed or run.

### GitHub authentication and publishing readiness

- `gh` CLI: **not installed** (no installation attempted).
- Git credential helper: `osxkeychain`; a non-printing `git credential fill`
  read showed HTTP credentials are present for `github.com`
  (`username_present=yes`, `password_present=yes`; values were not displayed).
  `git ls-remote origin` succeeds.
- Unauthenticated GitHub API repository lookup returns 404 (private repository
  or unavailable unauthenticated).
- No token env variables are set. Whether the stored credential has write
  permission and satisfies GitHub push requirements is **not verified** without
  an actual authorized push; no push was attempted.

## 8. Remaining tasks and blockers

1. **Human reviewer confirmation:** actual reviewer must complete and sign the
   blank template with name, role/affiliation, date, 20 decisions, confirmation,
   and signature. Until then, human approval is not verified.
2. **Project-owner publishing approval:** approve refreshing the unstaged
   documentation/ignore/test updates and adding the two new docs to the index,
   then commit and push. No staging/commit/push has occurred.
3. **GitHub publishing:** remote `ui-redesign` does not exist; after approval
   stage, commit, and push using the commands below. Stored keychain credentials
   exist, but write permission is unverified.
4. **Remote CI:** run and verify all three jobs only after authorized push. No
   run ID or pass result exists yet and none is claimed.
5. **Demo video:** not created/recorded by instruction; README still marks it
   pending. Do not fabricate a link.
6. **No other technical blockers found:** Docker Compose, health, chat, DB,
   tests, lint, and local evaluations pass on this host. The host-port admin
   403 is expected; use container-local access or configure `ASKZ_ADMIN_TOKEN`.

## 9. Approval gate and exact next commands

Do not run these until the project owner explicitly approves publishing. The
first block is read-only verification; the second block stages explicit paths,
commits, and pushes.

```bash
# Read-only review (safe; no staging/commit/push)
git branch --show-current
git rev-parse HEAD
git status --short
git diff --cached --check; echo "exit=$?"  # expected 2: pre-existing whitespace warnings (see Section 7)
git diff --check
git diff --cached --name-only | wc -l   # currently 108
```

After explicit owner approval to stage the approved updates and publish:

```bash
git add -- \
  .dockerignore \
  README.md \
  reports/final_audit_20261130.md \
  reports/final_audit_20261219.md \
  tests/test_api_rag_integration.py \
  reports/final_delivery_audit_20261225.md \
  reports/runs/week5_fact_aliases_20261130_200900/week5_reviewer_confirmation_template.md

git diff --cached --check; echo "exit=$?"  # expected 2: 352 pre-existing whitespace warnings remain in unchanged CSV/worksheet artifacts
git diff --cached --name-only | wc -l   # expect 110

git commit -F - <<'EOF'
Complete Ask Zalvantic Weeks 5-8 delivery and final audit evidence

- Add grounded generation, safety guardrails, API/SSE, widget, Docker/CI
- Add evaluation datasets, reports, and final documentation
- Record verified Docker Compose startup and preserve reviewer placeholders
EOF

git push -u origin ui-redesign
git ls-remote --heads origin ui-redesign
```

After the push, verify the three jobs (`Lint (ruff)`, `Tests (pytest)`, and
`Docker image build`) at:

`https://github.com/mateenshabbir910-blip/zalvantic-ask-zalvantic-mateen-shabbir/actions/workflows/ci.yml`

Remote CI cannot be marked passed until that run actually executes and all three
jobs succeed. `gh` is not installed; installing any tool requires separate
permission.

---

## Appendix: Complete changed-file manifest (110 proposed files)

This list is the union of the 108 paths currently staged in the Git index and
the two new documentation files created by this audit. Paths are sorted. Files
in the `5 unstaged tracked modifications` group are refreshed versions of paths
already in this list and must be staged after approval.

```text
.dockerignore
.env.example
.github/workflows/ci.yml
.gitignore
Dockerfile
README.md
data/evaluation/week5_questions.json
data/evaluation/week6_adversarial.json
docker-compose.yml
docs/security.md
pyproject.toml
reports/baseline_week5_week6_20261124_085717.md
reports/final_audit_20261130.md
reports/final_audit_20261219.md
reports/final_delivery_audit_20261225.md
reports/final_week5_week6_20261124_090533.md
reports/final_week8_20261125_194547.md
reports/final_week8_admin_route_fix_20261126_082820.md
reports/final_week8_build_engineering_scope_20261127_111527.md
reports/final_week8_nested_categories_20261126_084751.md
reports/runs/frontend_verification_20261130/frontend_verification.md
reports/runs/frontend_verification_20261130/viewport_1280.png
reports/runs/frontend_verification_20261130/viewport_1440.png
reports/runs/frontend_verification_20261130/viewport_360.png
reports/runs/frontend_verification_20261130/viewport_390.png
reports/runs/frontend_verification_20261130/viewport_768.png
reports/runs/week5_fact_aliases_20261130_200900/week5_evaluation.csv
reports/runs/week5_fact_aliases_20261130_200900/week5_evaluation.json
reports/runs/week5_fact_aliases_20261130_200900/week5_human_review_worksheet.json
reports/runs/week5_fact_aliases_20261130_200900/week5_human_review_worksheet.md
reports/runs/week5_fact_aliases_20261130_200900/week5_reviewer_confirmation_template.md
reports/runs/week5_final_20261130_120316/week5_evaluation.csv
reports/runs/week5_final_20261130_120316/week5_evaluation.json
reports/runs/week5_final_20261130_120316/week5_manual_review.json
reports/runs/week5_final_audit_20261130_114700/week5_evaluation.csv
reports/runs/week5_final_audit_20261130_114700/week5_evaluation.json
reports/runs/week5_polish_final_20261130_195720/week5_evaluation.csv
reports/runs/week5_polish_final_20261130_195720/week5_evaluation.json
reports/runs/week5_stage_d_20261123_213949/week5_evaluation.csv
reports/runs/week5_stage_d_20261123_213949/week5_evaluation.json
reports/runs/week5_stage_d_20261123_214344_evidence_pack/week5_evaluation.csv
reports/runs/week5_stage_d_20261123_214344_evidence_pack/week5_evaluation.json
reports/runs/week5_stage_d_20261123_214344_evidence_pack/week5_manual_review.json
reports/runs/week6_safety_20261124_090223/week6_safety_evaluation.csv
reports/runs/week6_safety_20261124_090223/week6_safety_evaluation.json
reports/runs/week6_safety_20261130_062947/week6_safety_evaluation.csv
reports/runs/week6_safety_20261130_062947/week6_safety_evaluation.json
reports/runs/week6_safety_20261130_191944/week6_safety_evaluation.csv
reports/runs/week6_safety_20261130_191944/week6_safety_evaluation.json
reports/week5_evaluation.csv
reports/week5_evaluation.json
reports/week5_final_audit_20261130.md
reports/week5_stage_d_summary_20261123_214344.md
reports/week6_safety_summary_20261124_090223.md
requirements-dev.txt
requirements.txt
scripts/evaluate_week5.py
scripts/evaluate_week6_safety.py
src/askz/api/__init__.py
src/askz/api/__main__.py
src/askz/api/config.py
src/askz/api/database.py
src/askz/api/main.py
src/askz/api/pipeline.py
src/askz/api/privacy.py
src/askz/api/rate_limit.py
src/askz/api/routes.py
src/askz/api/schemas.py
src/askz/api/streaming.py
src/askz/category_scope.py
src/askz/chunking.py
src/askz/generation.py
src/askz/greetings.py
src/askz/guardrails.py
src/askz/hybrid_search.py
src/askz/retrieval.py
src/askz/roman_urdu.py
tests/conftest.py
tests/test_api_chat.py
tests/test_api_cors.py
tests/test_api_health.py
tests/test_api_privacy.py
tests/test_api_rag_integration.py
tests/test_api_rate_limit.py
tests/test_api_streaming.py
tests/test_api_unanswered.py
tests/test_api_widget.py
tests/test_broad_service_categories.py
tests/test_chunking.py
tests/test_evaluation_reporting.py
tests/test_generation.py
tests/test_generation_stage_b.py
tests/test_greetings.py
tests/test_guardrails.py
tests/test_hybrid_normalization.py
tests/test_hybrid_search.py
tests/test_nested_service_categories.py
tests/test_paraphrased_category_query.py
tests/test_prompt_injection.py
tests/test_retrieval_expansion.py
tests/test_roman_urdu.py
tests/test_summary_category_answers.py
tests/test_validator_stage_c.py
tests/test_week5_quality_polish.py
tests/test_week6_safety.py
widget/app/app.css
widget/app/app.js
widget/askz-widget.js
widget/demo.html
widget/index.html
```

Excluded from the proposed commit and preserved locally: the 15 excluded
untracked files listed in Section 6, and all ignored local files listed there.
