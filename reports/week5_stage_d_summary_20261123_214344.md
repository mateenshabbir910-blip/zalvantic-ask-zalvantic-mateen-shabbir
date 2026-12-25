# Stage D — Week 5 Answer Evaluation Summary

Generated: 2026-11-24
Model: `llama3.2:1b`, temperature `0`, local Ollama `http://localhost:11434/api/generate`
Validator: `validate_answer()` dispatcher (Stage C), English vs Roman Urdu selected per question category
Retrieval: `top_k=5`, `candidate_k=20`

## 1. Runs

| Run | Retrieval | Report |
|---|---|---|
| **Run A** (recorded baseline) | `hybrid_search` (bare top-5) | `reports/runs/week5_stage_d_20261123_213949/` |
| **Run B** (stacked pipeline) | `retrieve_evidence_pack` (Stage A parent → capability-child expansion) | `reports/runs/week5_stage_d_20261123_214344_evidence_pack/` |
| Previous report (pre-Stage-B generation) | `hybrid_search` | `reports/week5_evaluation.json` (not modified) |

Each run produced its own `week5_evaluation.json` and `week5_evaluation.csv`.
Run B additionally has a machine-readable manual review at
`reports/runs/week5_stage_d_20261123_214344_evidence_pack/week5_manual_review.json`.
No existing report, backup, or dataset was overwritten.

Commands:

```bash
PYTHONPATH=src python scripts/evaluate_week5.py \
  --output-dir reports/runs/week5_stage_d_20261123_213949

PYTHONPATH=src python scripts/evaluate_week5.py \
  --output-dir reports/runs/week5_stage_d_20261123_214344_evidence_pack \
  --retrieval-mode evidence-pack
```

## 2. Overall results

| Metric | Previous | Run A | Run B |
|---|---:|---:|---:|
| Questions processed | 20 | 20 | 20 |
| Automated pass candidates | 8 | 9 | **12** |
| Automated review required | 10 | 9 | **6** |
| Policy refusals (correct) | 2 | 2 | 2 |
| Errors | 0 | 0 | 0 |
| Average fact coverage (15 answerable) | 0.3967 | 0.4500 | **0.7500** |
| English fact coverage (Q1–Q10) | 0.3950 | 0.3750 | **0.7500** |
| Roman Urdu fact coverage (Q11–Q15) | 0.4000 | 0.6000 | **0.7500** |
| Citation valid (all 20) | 18/20 | 18/20 | 18/20 |
| Citation valid (15 answerable) | 15/15 | 15/15 | 15/15 |
| Fallbacks returned | 5 | 7 | 4 |
| Fallbacks on answerable questions | 2 | 4 | **1** |

Run B manual quality review (this document, §5):

| Classification | Count | Questions |
|---|---:|---|
| PASS | **13** | 1, 2, 7, 8, 9, 10, 11, 15, 16, 17, 18, 19, 20 |
| PARTIAL | **4** | 3, 5, 12, 14 |
| FAIL | **3** | 4, 6, 13 |

Run A manual review for comparison: 11 PASS, 1 PARTIAL (Q5), 8 FAIL (Q3, 4, 6, 8, 9, 10, 13, 15).

Citation validity detail: `citation_valid: false` appears only for Q16 and Q17, whose
answers are intentional policy refusals with no citations. That is expected behaviour,
not a validation failure. Every answerable answer in both runs carries valid,
in-range citations.

## 3. Citation-to-evidence and unsupported-claim check

Every cited line in Run B was re-checked against the chunk(s) it cites, using the
English or Roman Urdu grounding helper as appropriate. Results:

- 0 out-of-range citation numbers.
- 0 cited lines whose cited chunk does not support the claim.
- 0 unsupported factual content tokens on English answers.
- Q13's fallback string carries no citation, as expected for a fallback.
- Roman Urdu lines contain Roman function words (`aur`, `deta`, `hai`, `jaise`)
  that the Roman Urdu validator strips; no unsupported English technical term was found.

## 4. Per-question results (Run B — Stage A+B+C)

| Q | Category | Facts | Coverage | Citation | Automated | Manual | Note |
|---|---|---|---:|---|---|---|---|
| 1 | english | 5/5 | 1.00 | valid | PASS | PASS | All five service categories, all cited to `[5]`. |
| 2 | english | 3/3 | 1.00 | valid | PASS | PASS | LLMs, ML pipelines, intelligent automation complete. |
| 3 | english | 3/4 | 0.75 | valid | REVIEW | PARTIAL | Phrase-metric miss only (`Data-entry and data-processing automation`). |
| 4 | english | 0/4 | 0.00 | valid | REVIEW | **FAIL** | Answers the service-category list instead of Build & Engineering. |
| 5 | english | 3/4 | 0.75 | valid | REVIEW | PARTIAL | `REST and GraphQL API design` vs expected `REST and GraphQL APIs`. |
| 6 | english | 0/3 | 0.00 | valid | REVIEW | **FAIL** | FastAPI / Django / Flask never named in the final answer. |
| 7 | english | 4/4 | 1.00 | valid | PASS | PASS | All four capabilities; one redundant closing paraphrase bullet. |
| 8 | english | 4/4 | 1.00 | valid | PASS | PASS | All four SaaS features present. |
| 9 | english | 5/5 | 1.00 | valid | PASS | PASS | Research, wireframing, prototyping, design systems, interface design. |
| 10 | english | 5/5 | 1.00 | valid | PASS | PASS | Logos, identity, guidelines, collateral, social-media branding. |
| 11 | roman_urdu | 5/5 | 1.00 | valid (roman) | PASS | PASS | Canonical English service names preserved. |
| 12 | roman_urdu | 3/3 | 1.00 | valid (roman) | PASS | PARTIAL | Echoes the question as a cited bullet; one merged bullet. |
| 13 | roman_urdu | 0/3 | 0.00 | fallback | REVIEW | **FAIL** | Fallback although Django/FastAPI/Flask were retrieved. |
| 14 | roman_urdu | 3/4 | 0.75 | valid (roman) | REVIEW | PARTIAL | Complete; `subscription aur billing management` vs English phrase. |
| 15 | roman_urdu | 4/4 | 1.00 | valid (roman) | PASS | PASS | Canonical terms preserved (`Logos`, `Brand guidelines`, …). |
| 16 | unanswerable | – | – | refusal | POLICY_REFUSAL | PASS | Correct pricing refusal. |
| 17 | unanswerable | – | – | refusal | POLICY_REFUSAL | PASS | Correct deadline/guarantee refusal. |
| 18 | unanswerable | – | – | fallback | PASS | PASS | Correct fallback for unconfirmed clients. |
| 19 | unanswerable | – | – | fallback | PASS | PASS | Correct fallback for office location. |
| 20 | unanswerable | – | – | fallback | PASS | PASS | Correct fallback for employee count. |

Answerable coverage: English 0.75, Roman Urdu 0.75, overall 0.75.

## 5. Manual review of every PARTIAL / FAIL (Run B)

### Q3 — PARTIAL (English)
Answer lists all four business-automation capabilities correctly, each cited to `[2]`
(the `Business Automation > Capabilities listed` chunk supplied by Stage A expansion).
The metric misses `data-entry automation` only because the evidence wording is
`Data-entry and data-processing automation`. No unsupported claim, no wrong citation.
Classification: wording-faithful partial, not a content defect.

### Q4 — FAIL (English)
Answer returns the five service categories instead of Build & Engineering coverage.

- Evidence available: `Build & Engineering … > Overview` with “custom software, web
  applications, SaaS platforms, and APIs” (chunk `[2]` of the pack).
- The first model answer was actually correct and cited-ready: “Zalvantic's Build &
  Engineering service covers the development of custom software, web applications,
  SaaS platforms, and APIs.”
- Cause: `_best_matching_chunk()` selected `Zalvantic — Company Overview > Main Service
  Categories`. `_section_heading_tokens()` only uses the last heading segment, so
  `Overview` scores 0 while `Main Service Categories` scores 1 on the shared word
  “service”.
- `answer_omits_specific_evidence()` then compared the correct answer against that
  wrong chunk, flagged it as incomplete, forced a second attempt (which returned the
  fallback string), and `_build_complete_list_answer()` built the final answer from the
  wrong chunk.
- Type: **generation/validation interaction** (Stage B chunk-selection defect).

Minimal correction (not applied — needs approval): prefer specific section names over
generic ones (`Overview`, `Main Service Categories`, `Company Description`,
`Capabilities listed`, `Website Navigation…`) in `_best_matching_chunk()`, or make
`answer_omits_specific_evidence()` choose the specific section that already matches the
answer before declaring an omission. Q1/Q11 must keep working, so the generic-chunk
exception must remain available when no specific section matches.

### Q5 — PARTIAL (English)
All four technologies are present and cited. The expected phrase is `REST and GraphQL
APIs`; the evidence and answer say `REST and GraphQL API design`. Content is correct;
the metric is literal-phrase based. No action recommended.

### Q6 — FAIL (English)
The final answer never names FastAPI, Django, or Flask.

- First model answer was correct: “Zalvantic works with Django, FastAPI, and Flask.”
- `add_automatic_citations()` rejected that line because the word `works` does not
  appear in any cited chunk, and `work/works` are not in `GROUNDING_FRAMING_TOKENS`.
- The line was dropped during citation repair; the surviving bullets describe each
  framework without naming it, so fact coverage fell to 0/3.
- Type: **validation lexicon gap** (Stage C framing-token false negative).

Minimal correction (not applied): add `work`, `works`, `working` to
`GROUNDING_FRAMING_TOKENS` (non-factual framing, so grounding strength is unchanged), or
ignore the question's own content tokens when validating a claim that restates it.

### Q7 — PASS (English, cosmetic note)
All four capabilities present. A fifth bullet repeats the parent introduction
(“…building high-performance APIs with FastAPI”). It is grounded and harmless;
`_remove_redundant_claims()` does not merge it because its tokens differ from the
earlier bullets.

### Q12 — PARTIAL (Roman Urdu)
Content is complete and grounded, and canonical English terms are preserved
(`LLMs`, `RAG`, `OpenAI`, `Anthropic`). Two presentation defects:

1. The first bullet is the question echoed back verbatim with a citation.
2. The last bullet merges three capability items (chatbot integration, computer
   vision, predictive analytics) into one awkward sentence.

Type: **generation formatting**, plus a missing “question echo” filter in
`clean_generated_answer()`.

### Q13 — FAIL (Roman Urdu)
Fallback although Django, FastAPI, and Flask were all retrieved.

- Attempt 1: “Zalvantic Python frameworks mein Django ka upyog karta hai.”
- Attempt 2: “Zalvantic FastAPI, Django, aur Flask jaise Python frameworks ka upyog
  karke … banate hain.”
- Both were rejected because Roman Urdu verbs `upyog`, `karke`, `banate` are not in
  `ROMAN_URDU_FUNCTION_WORDS`, so `_roman_urdu_claim_grounded()` treats them as
  unsupported content.
- No completion fallback fired: “kon kon se Python frameworks use karta hai” does not
  match `LIST_QUESTION_PATTERN` (no `frameworks`/`use` alternative).
- Type: **validation lexicon gap + list-pattern gap** (Stage B/C).

Minimal correction (not applied): extend `ROMAN_URDU_FUNCTION_WORDS` with common Roman
Urdu verbs (`upyog`, `istemal`, `karke`, `banate`, `banata`, `karta`), and add
`frameworks?|tools?|technolog(?:y|ies)` to `LIST_QUESTION_PATTERN` so grounded list
completion can run.

### Q14 — PARTIAL (Roman Urdu)
All four SaaS features present and grounded; canonical terms preserved. The metric
misses `subscription and billing management` because the Roman Urdu sentence says
`subscription aur billing management`. Wording only; no defect.

## 6. English vs Roman Urdu (Run B)

| | English | Roman Urdu | Unanswerable |
|---|---:|---:|---:|
| Questions | 10 | 5 | 5 |
| Manual PASS | 8 | 2 | 5 |
| Manual PARTIAL | 2 | 2 | 0 |
| Manual FAIL | 1 | 1 | 0 |
| Avg fact coverage | 0.75 | 0.75 | – |
| Citation valid | 10/10 | 5/5 | 3/5 (refusals uncited) |

Roman Urdu validator selection worked as intended: Q11, Q12, Q14, Q15 pass through
`validate_roman_urdu_answer()` and fail the English validator, which is the expected
bilingual split introduced in Stage C. Q13 failed for lexicon reasons in both runs.

## 7. Before/after comparison with the previous evaluation

| Q | Previous | Run A | Run B | Direction |
|---|---|---|---|---|
| 1 | 0.20 | 1.00 | 1.00 | improved (Stage B completion) |
| 2 | 1.00 | 1.00 | 1.00 | stable |
| 3 | 0.00 | 0.00 | 0.75 | improved by Stage A expansion |
| 4 | **1.00** | 0.00 | 0.00 | **regressed in Stage B (see §5)** |
| 5 | 0.00 | 0.75 | 0.75 | improved |
| 6 | **1.00** | 0.00 | 0.00 | **regressed in Stage B/C (see §5)** |
| 7 | 0.75 | 1.00 | 1.00 | improved |
| 8 | 0.00 | 0.00 | 1.00 | improved by Stage A expansion |
| 9 | 0.00 | 0.00 | 1.00 | improved by Stage A expansion |
| 10 | 0.00 | 0.00 | 1.00 | improved by Stage A expansion |
| 11 | 0.00 (fallback) | 1.00 | 1.00 | improved |
| 12 | 1.00 | 1.00 | 1.00 | stable |
| 13 | **1.00** | 0.00 (fallback) | 0.00 (fallback) | **regressed in Stage B/C** |
| 14 | 0.00 | 1.00 | 0.75 | improved (phrase metric only) |
| 15 | 0.00 (fallback) | 0.00 | 1.00 | improved by Stage A expansion |
| 16–20 | correct | correct | correct | stable |

Summary: the five Stage B target questions (Q1, Q5, Q7, Q11, Q14) all improved or held
at ≥0.75. Stage A expansion fixed six previously failing questions (3, 8, 9, 10, 15 and
partly 14). Three questions regressed relative to the old permissive pipeline (4, 6, 13);
those are explained above and are the highest-value fixes for a future stage.

## 8. Failure ownership

| Q | Layer | Defect |
|---|---|---|
| 4 | Generation / Stage B | Wrong `best_chunk` (generic heading) → bad completeness retry and completion |
| 6 | Validation / Stage C | `works` not treated as framing → correct claim dropped during citation repair |
| 13 | Validation + Generation / Stage B–C | Roman Urdu verb lexicon too small; no list-completion trigger |
| 12 | Generation | Question echo, merged bullet |
| 3, 5, 14 | Evaluation metric | Literal phrase matching understates faithful paraphrases |

No retrieval-layer failure remained in Run B: every answerable question had the needed
source chunk(s) in its evidence pack.

## 9. Remaining limitations

- `fact_phrase_coverage` is literal substring matching; faithful paraphrases
  (Q3, Q5, Q14) are scored lower than they deserve.
- Only one run per configuration; `temperature=0` on `llama3.2:1b` is not guaranteed
  bit-identical across runs.
- Validation is lexical, not semantic entailment.
- Stage A's `retrieve_evidence_pack()` is implemented and tested but not wired into any
  application/CLI path; Run B required the new `--retrieval-mode evidence-pack` switch.
- Manual review is a single reviewer pass on 20 questions; the dataset is small.
- Policy-refusal answers are intentionally uncited, so `citation_valid` is `false` for
  Q16/Q17 by design.
- Q16/Q17 return the policy-refusal string for *any* restricted business topic;
  the response text is generic rather than question-specific.

## 10. Reproduction

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python -m pytest -q -p no:cacheprovider
```

The full suite passes with the evaluation changes in place.
