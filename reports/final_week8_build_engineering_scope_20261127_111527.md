# Week 8 Build & Engineering Category-Scoping Fix

Timestamp: 2026-11-27 11:15:27 PST
Branch: `week-8-ship`
HEAD: `29f00b9 Complete Week 4 hybrid retrieval and benchmark`

No stage, commit, push, merge, reset, clean, revert, stash, or PR was
performed. Existing Week 8 changes were preserved. No knowledge-base file was
changed.

---

## 1. Summary

| Item | Result |
|---|---|
| Exact query | `What services are included under Build & Engineering?` |
| Reported defect | Five parent categories returned as if they were Build & Engineering services |
| Correct source detail | `custom_software.md` has five capability lists under Build & Engineering |
| Root cause | Category-title alias mismatch plus incomplete category-wide retrieval and best-chunk selection |
| Fix | Alias-aware category scope, category-wide capability-list expansion, and capability-list preference |
| New regression tests | 4 |
| Targeted tests | **54 passed** |
| Full suite | **338 passed** |
| Ruff / diff check | **All checks passed / exit 0** |
| Live API | **Answered with all 20 Build & Engineering capability items, no parent-category list** |
| Protected artifacts | **All 27 hashes matched** |

---

## 2. Knowledge-base structure

`data/raw/custom_software.md` is titled:

```text
Build & Engineering — Custom Software and Web Development
```

It contains five service sections, each with a `Capabilities listed` child:

| Service section | Capability items |
|---|---:|
| Custom Software Development | 4 |
| Software Development | 4 |
| Web Development | 4 |
| SaaS Development | 4 |
| API Development | 4 |
| **Total** | **20** |

`data/raw/company_overview.md` separately contains the five parent categories:

```text
Build & Engineering
AI & Automation
Python Backend
Design & Brand
Strategy & Consulting
```

Those five categories are a company-level index, not the capability list for
Build & Engineering.

---

## 3. Exact retrieval trace before the fix

Retrieval used BM25 + E5 (`intfloat/multilingual-e5-small`) + RRF (`k=60`,
candidate depth 20, top 5), followed by capability-list expansion.

Evidence pack before the fix:

| # | Chunk | Capability list? |
|---|---|---|
| 1 | `Build & Engineering — Custom Software and Web Development > Overview` | No |
| 2 | `Build & Engineering — Custom Software and Web Development > SaaS Development` | No |
| 3 | `Zalvantic — Company Overview > Main Service Categories` | No |
| 4 | `Build & Engineering — Custom Software and Web Development > API Development` | No |
| 5 | `Build & Engineering — Custom Software and Web Development > SaaS Development > Capabilities listed` | Yes |

Only **one of the five** Build & Engineering capability lists reached the
pack. The other four lists were never retrieved or expanded.

`_best_matching_chunk()` then selected the generic `Overview` chunk. All Build
chunks tied on the document-title tokens (`build`, `engineering`), and
`Overview` appeared first in the reordered pack.

---

## 4. Root cause

Three related gaps caused the category-specific failure:

1. **Document-title alias mismatch.** The question names only
   `Build & Engineering`, but the document title is
   `Build & Engineering — Custom Software and Web Development`.
   `_capability_list_scope()` required the *entire* ancestor heading token set
   to be a subset of the question, so the Build & Engineering category was not
   recognised as the shared ancestor of its five capability lists. This is not
   the same as the earlier AI & Automation problem, where the title tokens were
   already fully named by the question.

2. **Incomplete category-wide retrieval.** Top-k retrieval contained only the
   SaaS capability list. Parent-child expansion only adds a child when the
   selected parent's own section name matches the question. The Build
   `Overview` and section introductions do not contain `build` or `engineering`
   in their own heading segments, so their capability children were not added.
   The evidence pack therefore could not answer the category-wide question
   completely.

3. **Wrong best-chunk selection and fallback gate.** Because the best chunk was
   the generic `Overview`, answer filtering was scoped to the overview citation
   and `_build_complete_list_answer()` did not treat the overview as a
   category-wide list. Meanwhile `Main Service Categories` remained in context,
   so the model could return the five parent categories instead of the actual
   Build & Engineering capabilities.

The current code reproduced the defect as a generic `Overview` sentence. The
reported five-category output is explained by the same scoping gap: the
company-level category chunk remained available as an answer source while the
Build category was not expanded or scoped to its five capability lists.

---

## 5. Fix

All changes are general structural matching. No category names, answers, or
category-to-service mappings were hardcoded.

### `src/askz/chunking.py`

Added `heading_name_aliases()`, which returns a heading's full name plus shorter
aliases split on an em dash, en dash, or colon. For example, the title above
yields both:

- `Build & Engineering — Custom Software and Web Development`
- `Build & Engineering`
- `Custom Software and Web Development`

### `src/askz/retrieval.py`

Added alias-aware category detection:

- `_named_category_prefixes()` finds heading-path prefixes explicitly named by
  the question.
- `_segment_names_question()` requires at least two matching heading tokens, so
  generic one-word matches do not widen scope.
- `_is_under_prefixes()` keeps category scoping structural.

During evidence packing, every capability list under a named category is now
included, even if only one list reached top-k. If the chunk budget is full,
unrelated chunks are removed first, then category introductions. The existing
parent-child expansion and budget limits remain in place.

For the Build & Engineering query, this removes the unrelated
`Main Service Categories` chunk when room is needed and includes all five
capability lists.

### `src/askz/generation.py`

- `_capability_list_scope()` now recognises a category through heading aliases.
  It returns every capability list under the named category, whether the best
  chunk is itself a capability list or a generic category overview.
- `_has_named_category_overlap()` lets `_best_matching_chunk()` prefer a
  capability list when the question names its ancestor category.
- `_best_matching_chunk()` also gives an extra preference to a capability list
  whose immediate parent section is fully named by the question, keeping
  specific-subsection questions scoped to one list.

No model, temperature, prompt, guardrail, retrieval parameter, or
knowledge-base content was changed.

---

## 6. Regression tests added

In `tests/test_nested_service_categories.py`:

1. `test_category_questions_expand_every_capability_list_under_that_category`
   checks all five document categories expand to every child capability list
   (Build & Engineering 5, AI & Automation 2, Python Backend 3, Design & Brand
   2, Strategy & Consulting 2).
2. `test_build_engineering_scope_covers_all_document_capability_lists` checks
   the exact Build & Engineering query resolves to all five Build capability
   lists.
3. `test_specific_build_subsection_stays_scoped_to_its_own_list` checks a
   specific subsection (`SaaS Development`) does not expand to sibling lists.
4. `test_build_engineering_answer_never_returns_parent_categories` feeds the
   model the five parent categories twice and verifies the final answer contains
   all 20 Build capability items, none of the five parent categories, and valid
   citations.

Existing AI & Automation and workflow tests were retained unchanged.

---

## 7. Test results

| Command | Result |
|---|---|
| `python -m pytest tests/test_nested_service_categories.py tests/test_generation_stage_b.py tests/test_retrieval_expansion.py -q` | **54 passed** |
| `python -m pytest -q` | **338 passed** |
| `PYTHONPATH=. pytest -q` | **338 passed** |
| `ruff check .` | **All checks passed** |
| `git diff --check` | **exit 0** |

Note: a bare `pytest -q` in this environment cannot import the untracked
`scripts` package used by the Week 5/6 test modules. This is a pre-existing
test-invocation path issue, not a code failure. The project’s documented
command, `python -m pytest -q`, passes the full suite. No unrelated test
configuration was changed.

The full-suite count increased from 334 to 338 with the four new regression
tests.

---

## 8. Live API verification

Server: local FastAPI on port 8015, real local `llama3.2:1b`, temporary SQLite
database outside the repository. The server was stopped and the temporary
database removed afterward.

### Exact query

`What services are included under Build & Engineering?`

Live response status: `answered` (English).

Returned all 20 capability items with accurate citations:

```text
- Multi-tenant architecture [4]
- Subscription and billing management [4]
- User authentication and role-based access control [4]
- SaaS API development [4]
- Full-stack web applications [5]
- REST and GraphQL API design [5]
- Database architecture and optimization [5]
- Microservices and cloud-native systems [5]
- Frontend and backend development [6]
- Mobile application development for iOS and Android [6]
- Cloud-native application development [6]
- Agile, iterative delivery [6]
- Responsive web design [7]
- Performance optimization and caching [7]
- SEO-friendly development [7]
- CMS integration, including WordPress and Strapi [7]
- RESTful API design and development [8]
- GraphQL APIs [8]
- OAuth and JWT authentication [8]
- API documentation and testing [8]
- Zalvantic describes developing scalable software-as-a-service platforms. [2]
```

The final line is a supported SaaS Development introduction from
`custom_software.md`, not one of the five parent categories. All sources
reported by the API are in `custom_software.md`; no `company_overview.md`
parent-category source is cited.

### Existing behavior preserved through the live API

| Query | Result |
|---|---|
| `What services are included under AI & Automation?` | All 8 items across Business Automation and AI Integration, citations [2] and [3] |
| `What services are included under Workflow automation and orchestration?` | Only `Workflow automation and orchestration [1]` |
| `Explain workflow automation and orchestration services offered by Zalvantic. Include the specific solutions and examples.` | Only `Workflow automation and orchestration [3]` |

No sibling services or unrelated Strategy & Consulting items appeared.

---

## 9. Files changed

| File | Change |
|---|---|
| `src/askz/chunking.py` | Added shared heading-alias helper |
| `src/askz/retrieval.py` | Added alias-aware category expansion and budget-aware pruning |
| `src/askz/generation.py` | Added alias-aware category scope and capability-list preference |
| `tests/test_nested_service_categories.py` | Added 4 regression tests |
| `reports/final_week8_build_engineering_scope_20261127_111527.md` | This report |

No source knowledge-base file, evaluation dataset, Week 5/6 report, frontend,
deployment file, or generation backup was changed.

---

## 10. Protected Week 5/6 verification

SHA-256 hashes were recorded before and after the work. All **27** hashes
matched, including the 13 baseline-protected artifacts:

- Week 5 question dataset and evaluation JSON/CSV files
- Week 5 Stage D run and evidence-pack outputs
- Week 5 manual review and summary
- Week 6 adversarial dataset, safety run outputs, and summary
- Week 5/6 evaluation runner scripts and tests
- `src/askz/generation.py.backup` and `src/askz/generation.py.backup2`

No protected artifact was modified.

---

## 11. Remaining limitations

- The knowledge base lists Build & Engineering capabilities only as bullets;
  there are no deeper service definitions, solutions, or examples to add.
- The answer is long because the category genuinely contains 20 capability
  items across five service sections.
- Citation and grounding validation remain lexical, not full semantic
  entailment.
- The 1B local model can still add a supported parent-section sentence; it no
  longer substitutes the five parent categories for the category's capabilities.
- Docker was not run; the fix is application-level and covered by the local
  suite and live host API.
- Existing Week 5 answer-quality limitations (Q4/Q6/Q13 failures and partial
  Q3/Q5/Q12/Q14) are unchanged.
