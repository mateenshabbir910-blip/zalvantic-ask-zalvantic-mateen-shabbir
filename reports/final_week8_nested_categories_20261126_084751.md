# Week 8 Nested Service-Category Retrieval Report

Timestamp: 2026-11-26 08:47:51 PST
Branch: `week-8-ship`
HEAD: `29f00b9 Complete Week 4 hybrid retrieval and benchmark`

No commit, stage, push, reset, clean, stash, or PR was performed. No knowledge
base file was changed.

---

## 1. Summary

| Item | Result |
|---|---|
| Correct chunks retrieved? | Yes. The Business Automation capability list is rank 1 for the workflow queries. |
| Correct source detail exists? | The bullet exists. Sub-services, solutions, and examples for it do **not** exist. |
| Main Q1 defect | Answer scoping kept only one child capability list under `AI & Automation`, dropping the AI Integration list. |
| Main Q2/Q3 defect | The answer omitted the named item and returned sibling services; the completeness check accepted 60% coverage of the whole list. |
| Fix | General ancestor/item scoping in answer selection and completeness checks. No category names hardcoded. |
| New tests | 9 regression tests. |
| Full suite | **334 passed**. |
| Live API check | All three questions now return only supported facts. |

---

## 2. Exact retrieval trace

Embedding model: `intfloat/multilingual-e5-small`.
Retrieval: BM25 + E5 + Reciprocal Rank Fusion (`k=60`, candidate depth 20,
top 5), then capability-list expansion.

### Query 1 — `What services are included under AI & Automation?`

Evidence pack (prompt order):

| # | Chunk | BM25 rank / score | Vector rank / score |
|---|---|---|---|
| 1 | `ai_automation.md::AI & Automation > Overview` | 1 / 4.784076 | 3 / 0.871631 |
| 2 | `ai_automation.md::AI & Automation > Business Automation > Capabilities listed` | 3 / 3.915188 | 1 / 0.880745 |
| 3 | `ai_automation.md::AI & Automation > AI Integration > Capabilities listed` | 6 / 2.621949 | 2 / 0.878815 |
| 4 | `ai_automation.md::AI & Automation > AI Integration` | 4 / 3.910693 | 4 / 0.849529 |
| 5 | `ai_automation.md::AI & Automation > Business Automation` | 2 / 3.924120 | 8 / 0.832673 |

Fused top 5: Overview (`0.032266`), Business Automation list (`0.032266`),
AI Integration list (`0.031281`), AI Integration intro (`0.031250`), Business
Automation intro (`0.030835`).

Both child lists were retrieved. The old answer path then selected only the
Business Automation list.

### Query 2 — `What services are included under Workflow automation and orchestration?`

| # | Chunk | BM25 rank / score | Vector rank / score |
|---|---|---|---|
| 1 | `ai_automation.md::AI & Automation > Business Automation > Capabilities listed` | **1 / 7.926281** | **1 / 0.878010** |
| 2 | `ai_automation.md::AI & Automation > Overview` | 3 / 4.862140 | 2 / 0.830511 |
| 3 | `ai_automation.md::AI & Automation > Business Automation` | 2 / 4.903625 | 6 / 0.820607 |
| 4 | `company_overview.md::Zalvantic — Company Overview > Main Service Categories` | 5 / 2.618304 | 4 / 0.822512 |
| 5 | `ai_automation.md::AI & Automation > AI Integration` | 4 / 4.024698 | 10 / 0.811437 |

The exact list containing `Workflow automation and orchestration` was ranked
first by both retrievers (RRF `0.032787`). Retrieval was correct.

### Query 3 — `Explain workflow automation and orchestration services offered by Zalvantic. Include the specific solutions and examples.`

| # | Chunk | BM25 rank / score | Vector rank / score | Expansion |
|---|---|---|---|---|---|
| 1 | `ai_automation.md::AI & Automation > Overview` | 3 / 4.862140 | 1 / 0.896353 | — |
| 2 | `ai_automation.md::AI & Automation > Business Automation` | 2 / 4.903625 | 2 / 0.894880 | — |
| 3 | `ai_automation.md::AI & Automation > Business Automation > Capabilities listed` | **1 / 7.926281** | 20 / 0.841702 | child of #2 |
| 4 | `ai_automation.md::AI & Automation > AI Integration` | 5 / 4.024698 | 3 / 0.872735 | — |
| 5 | `strategy_consulting.md::Strategy & Consulting > Digital Solutions` | 4 / 4.143624 | 5 / 0.866721 | — |
| 6 | `strategy_consulting.md::Strategy & Consulting > Digital Solutions > Capabilities listed` | 7 / 2.480652 | — | child of #5 |
| 7 | `company_overview.md::Zalvantic — Company Overview > Main Service Categories` | 6 / 2.618304 | 6 / 0.858297 | — |

The correct list is BM25 rank 1 but vector rank 20, so RRF put it at fused rank 7
and outside the top 5. Parent/child expansion added it after the Business
Automation intro. The `solutions`/`examples` wording also pulled in the
Strategy & Consulting `Digital Solutions` list.

---

## 3. Root cause

### Query 1: answer scoping, not retrieval

`_section_heading_tokens()` considered only the capability list's own heading
and its immediate parent (`Business Automation > Capabilities listed`), not the
shared document ancestor (`AI & Automation`). `_allowed_specific_numbers()`
therefore allowed only the single "best" list. When the model's grounded answer
contained both child lists, `_filter_answer_to_specific_sections()` removed the
AI Integration bullets. The fallback `_build_complete_list_answer()` rebuilt
only the Business Automation list.

Result: four Business Automation bullets instead of the eight items across both
AI & Automation child lists.

### Queries 2 and 3: missing source depth plus a weak omission check

The knowledge base contains:

- `AI & Automation > Business Automation > Capabilities listed`
  - `Workflow automation and orchestration`
  - `Data-entry and data-processing automation`
  - `CRM and ERP integration`
  - `Custom scripts and bots`

There is **no heading, chunk, or child list** for
`Workflow automation and orchestration`. It is a single bullet with no
sub-services, solutions, or examples.

The old completeness check compared the answer with the whole four-item list
and accepted coverage at 60%. Three of four items passed, so dropping the one
item the user asked about was not detected. In the observed path the model
produced sibling services, `clean_generated_answer()` removed the lead-in
line, and the three remaining bullets passed validation and filtering.

For Query 3 the model/repair path could also surface Strategy & Consulting
items because `solutions` and `examples` lexically match `Digital Solutions`.
Those are unrelated sibling capabilities, not workflow details.

---

## 4. Fix

All changes are in answer assembly, not retrieval configuration:

1. **Heading-path helper** — normalises `heading_path`/`heading` for old and new
   chunks.
2. **Capability-list scope** — if a list question names a shared ancestor, every
   capability list under that ancestor is in scope. If it names one specific
   subsection, only that subsection stays in scope. No category names are
   hardcoded.
3. **Named-item scope** — if the question names an item inside the best
   capability list (for example, the exact workflow bullet), only the named
   item(s) are emitted. Sibling services are not substituted for it.
4. **Completeness check** — an answer must include the named item and each list
   in an ancestor scope. The previous 60% whole-list tolerance can no longer
   hide a dropped named item.
5. **Filtering** — allowed citation numbers now follow the same scope, so
   genuinely related child lists are kept while unrelated sibling lists are
   still removed.

No model, prompt, temperature, retrieval parameter, chunking rule, guardrail,
or knowledge-base content was changed.

---

## 5. Results after the fix

Live API, `POST /chat` (SSE) with the real local `llama3.2:1b`:

### Query 1

```text
- Workflow automation and orchestration [2]
- Data-entry and data-processing automation [2]
- CRM and ERP integration [2]
- Custom scripts and bots [2]
- LLM and chatbot integration [3]
- Computer vision and image analysis [3]
- Predictive analytics and machine-learning models [3]
- Retrieval-Augmented Generation (RAG) systems [3]
```

Both child lists are present with separate citation numbers.

### Query 2

```text
- Workflow automation and orchestration [1]
```

The named item is no longer omitted, and the three sibling services are no
longer presented as if they were sub-services.

### Query 3

```text
- Workflow automation and orchestration [3]
```

No unrelated Strategy & Consulting items are returned. The knowledge base does
not contain workflow-specific solutions or examples to add.

---

## 6. Files changed

| File | Change |
|---|---|
| `src/askz/generation.py` | Added heading-path/item/ancestor scoping; updated filtering, completeness, and fallback |
| `tests/test_nested_service_categories.py` | New 9-test regression suite |
| `README.md` | Documented that service sub-items are bullets without nested detail |
| `reports/final_week8_nested_categories_20261126_084751.md` | This report |

No source knowledge-base file, evaluation dataset, Week 5/6 report, RAG
retrieval module, prompt, model, or frontend file was changed.

---

## 7. Tests and results

| Command | Result |
|---|---|
| `pytest tests/test_nested_service_categories.py -v` | **9 passed** |
| `pytest -q` | **334 passed** (was 325) |
| `ruff check .` | **All checks passed** |
| `git diff --check` | exit 0 |
| Live API check on port 8014 | 3/3 answered as above |
| Temporary database | Outside the repository, removed |

The new tests cover:

- The workflow item exists only as a Business Automation bullet.
- BM25 ranks the correct list first for both workflow queries.
- AI & Automation retrieval includes both child lists.
- Scope includes both lists for the shared ancestor and one list for a specific
  subsection.
- Letting an answer omit the AI Integration list triggers completion with both
  lists.
- Letting an answer return sibling services triggers the named-item fallback.
- Unrelated Strategy & Consulting capabilities are excluded.
- Generic mentions do not count as named items.

---

## 8. Does the correct source information exist?

| Information | Exists? |
|---|---|
| `AI & Automation` overview | Yes |
| `AI Integration` capability list (4 items) | Yes |
| `Business Automation` capability list (4 items) | Yes |
| `Workflow automation and orchestration` as a service bullet | Yes |
| Sub-services under workflow automation | **No** |
| Specific workflow solutions or examples | **No** |
| Separate workflow heading/chunk | **No** |

Query 1 is fully answerable from the knowledge base. Queries 2 and 3 are only
partially answerable: the assistant can confirm the bullet but cannot list
workflow-specific sub-services or examples. Closing that gap requires adding
explicit source content, not changing retrieval code.

---

## 9. Remaining manual verification

- Repeat the three questions in the browser and confirm the rendered bullets and
  citation numbers.
- Decide whether the knowledge base should gain an explicit workflow-automation
  subsection. That is a content decision and was intentionally not made here.
- The Docker container was not run (no Docker runtime installed); the change is
  application-level and covered by the full local suite.
