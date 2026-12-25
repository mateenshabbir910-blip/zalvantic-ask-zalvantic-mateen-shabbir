# Week 5 Final Answer-Quality Audit

Date: 2026-11-30
Branch: `ui-redesign`
Dataset: `data/evaluation/week5_questions.json` (20 questions)
Model: `llama3.2:1b`, temperature `0`
Retrieval: `evidence-pack` (`top_k=5`, `candidate_k=20`)
Validator: existing English/Roman Urdu citation and grounding validators

No expected answer, expected fact, threshold, dataset row, or evaluation rule
was changed to obtain these results.

## 1. Reproduce

```bash
source .venv/bin/activate
export PYTHONPATH=src
python scripts/evaluate_week5.py \
  --retrieval-mode evidence-pack \
  --output-dir reports/runs/week5_final_20261130_120316
```

## 2. Before and after

The "before" run is `reports/runs/week5_final_audit_20261130_114700/`.
The "after" run is `reports/runs/week5_final_20261130_120316/`.

| Metric | Before | After |
|---|---:|---:|
| Questions | 20 | 20 |
| Pass candidates | 11 | 14 |
| Review required | 7 | 4 |
| Correct policy refusals | 2 | 2 |
| Errors | 0 | 0 |
| Average fact coverage (15 answerable) | 0.7167 | 0.9333 |
| Citation valid (all 20) | 18/20 | 18/20 |
| Citation valid (15 answerable) | 15/15 | 15/15 |
| Fallbacks on answerable questions | 1 | 0 |

Per-question changes:

| Q | Before | After | Change |
|---|---|---|---:|
| 4 | REVIEW 0.50 | PASS 1.00 | +0.50 |
| 5 | REVIEW 0.00 | REVIEW 0.75 | +0.75 |
| 6 | REVIEW 0.00 | PASS 1.00 | +1.00 |
| 12 | PASS 1.00 (question echo) | PASS 1.00 (echo removed) | quality fix |
| 13 | REVIEW 0.00 | PASS 1.00 | +1.00 |
| 3, 7, 14 | REVIEW 0.75 | REVIEW 0.75 | unchanged phrase-metric partials |

The two `citation_valid: false` rows are Q16 and Q17, the intentional
pricing/deadline policy refusals with no citations. They are not validator
failures.

## 3. Confirmed root causes and fixes

### Q4 - wrong section and over-expansion

- Root cause: the Build & Engineering `Overview` only tied with its child
  sections because the question names the document category, and list handling
  then expanded the answer to all five capability lists. The summary sentence
  was buried.
- Fix: when a question only matches the document category, a category-summary
  section (`Overview`/`Introduction`/`Summary`) wins the tie; a list question
  whose best match is that summary stays scoped to the summary unless it
  explicitly asks what is included *under* the category.
- Result: the Overview sentence with custom software, web applications, SaaS
  platforms, and APIs; one valid citation.

### Q5 - generic "Software Development" won over "Custom Software Development"

- Root cause: both nested sections tied on the full heading path, and the
  generic section appeared first in retrieval order.
- Fix: on a tie, prefer the section with the larger specific (non-document)
  heading overlap.
- Result: the four Custom Software Development capabilities with a valid
  citation.

### Q6 and Q13 - framework names missing

- Root cause: the question names the `Python Backend` document but no child
  section. The first child (`Django Development`) won by retrieval order, so
  the model paraphrased only Django and dropped FastAPI and Flask. Roman Urdu
  verbs (`upyog`, `karta`) were also treated as unsupported content, and
  `frameworks` was not recognised as a list signal.
- Fixes:
  - Prefer the document summary on a category-only tie and order it first in
    the prompt, so the model sees the sentence that names all three frameworks.
  - Treat `framework(s)` as framing rather than factual claim content.
  - Add `framework(s)`, `tool(s)`, and `technolog(y/ies)` to the list-question
    signal.
  - Add `upyog`, `istemal`, `karke`, `karkay`, `banate/banata/banati/...` to the
    Roman Urdu function words; add `work/works/working/worked` to grounding
    framing tokens.
- Result: English and Roman Urdu answers name FastAPI, Django, and Flask with
  valid citations.

### Q12 - question echoed as a cited bullet

- Root cause: `clean_generated_answer()` preserved a line that was the question
  itself.
- Fix: drop any answer line that ends in `?` after citations are stripped.
- Result: the echo is gone; the remaining bullets are grounded.

## 4. Regression tests added

`tests/test_summary_category_answers.py` (7 tests):

- Build & Engineering summary question selects the Overview.
- Build & Engineering summary answer contains all four expected facts.
- Python framework question selects the Python Backend Overview.
- Python framework answer names FastAPI, Django, and Flask.
- The summary is ordered before child sections.
- The Roman Urdu framework question falls back to a grounded answer with all
  three frameworks.
- "What services are included under Build & Engineering?" still expands to the
  capability lists.

`tests/test_generation_stage_b.py` (1 test):

- `clean_generated_answer()` removes a question echo.

## 5. Manual review

Agent-assisted review of every answer is recorded in
`reports/runs/week5_final_20261130_120316/week5_manual_review.json`.
Human sign-off is still pending.

| Classification | Count | Questions |
|---|---:|---|
| PASS | 15 | 1, 2, 4, 6, 8, 9, 10, 11, 13, 15, 16, 17, 18, 19, 20 |
| PARTIAL | 5 | 3, 5, 7, 12, 14 |
| FAIL | 0 | - |

The remaining partials are not wrong answers:

- Q3, Q5, Q14: the content is correct; only the exact expected English phrase
  differs (`data-entry and data-processing automation`,
  `REST and GraphQL API design`, `subscription aur billing management`).
- Q7: the four listed FastAPI capabilities are present, but the parent
  introduction's `high-performance APIs` fact is not included.
- Q12: content and citations are correct; one bullet still merges several
  capabilities and is hard to read.

## 6. Verification commands

```bash
source .venv/bin/activate
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python -m pytest -q -p no:cacheprovider
ruff check .
git diff --check
```

Latest verified results: **420 passed**, Ruff clean, `git diff --check` clean.

## 7. Evidence files

- `reports/runs/week5_final_20261130_120316/week5_evaluation.json`
- `reports/runs/week5_final_20261130_120316/week5_evaluation.csv`
- `reports/runs/week5_final_20261130_120316/week5_manual_review.json`
- `reports/runs/week5_final_audit_20261130_114700/` (before run)
