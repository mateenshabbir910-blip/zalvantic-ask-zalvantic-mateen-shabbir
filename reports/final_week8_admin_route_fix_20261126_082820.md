# Week 8 Admin Route Fix Report

Timestamp: 2026-11-26 08:28:20 PST
Branch: `week-8-ship`
HEAD: `29f00b9 Complete Week 4 hybrid retrieval and benchmark`

No commit, push, stage, reset, clean, stash, or PR was performed.

---

## Reported issue

Opening `http://127.0.0.1:8000/admin` returned:

```json
{"detail":"Not Found"}
```

The API health endpoint, root endpoint, widget, and chat worked.

## Root cause

The dashboard was implemented only at `/admin/unanswered`:

```python
@router.get("/admin/unanswered", response_class=HTMLResponse,
            include_in_schema=False)
def admin_unanswered(request: Request):
    ...
```

No route, redirect, or static mount existed for `/admin`, so FastAPI returned
404. The router was registered correctly and the documentation consistently
named `/admin/unanswered`. The cause was a missing URL entry point, not a
missing router, missing dashboard, or broken static mount.

## Fix

The same dashboard handler is now registered at both paths using two FastAPI
route decorators:

```python
@router.get("/admin", response_class=HTMLResponse, include_in_schema=False)
@router.get("/admin/unanswered", response_class=HTMLResponse,
            include_in_schema=False)
def admin_unanswered(request: Request):
    ...
```

- `/admin` is now the primary, natural dashboard URL.
- `/admin/unanswered` remains fully supported as an alias for compatibility.
- Both paths call `_require_admin_access`, so local-only access and the optional
  `ASKZ_ADMIN_TOKEN` check apply equally.
- No redirect is involved; both URLs return the same HTML directly.

## Exact dashboard URL

- Primary: `http://127.0.0.1:8000/admin`
- Alias: `http://127.0.0.1:8000/admin/unanswered`
- In Docker, the dashboard remains local-only by design; use
  `docker compose exec api ...` as documented in `README.md` Section 3.

## Files changed

| File | Change |
|---|---|
| `src/askz/api/routes.py` | Registered the dashboard handler at `/admin` as well as `/admin/unanswered` |
| `tests/test_api_unanswered.py` | Added 3 route tests (root 200, alias parity, token protection at `/admin`) |
| `README.md` | Updated dashboard URL table, API reference, Docker admin section, security note, and troubleshooting |
| `docs/security.md` | Documented `/admin` and the `/admin/unanswered` alias |
| `reports/final_week8_admin_route_fix_20261126_082820.md` | This timestamped report |

No RAG, retrieval, generation, validation, frontend widget, or evaluation logic
was changed. No existing file was removed or overwritten.

## Tests added

1. `test_admin_root_serves_the_dashboard` — `/admin` returns HTTP 200,
   `text/html`, the dashboard title, and the unanswered total.
2. `test_admin_root_and_unanswered_alias_serve_the_same_page` — `/admin` and
   `/admin/unanswered` both return 200 with identical HTML.
3. `test_admin_root_requires_token_when_configured` — `/admin` returns 403
   without the configured token and 200 with it.

## Test results

| Command | Result |
|---|---|
| `python -m pytest tests/test_api_unanswered.py -v` | **11 passed** |
| `python -m pytest -q` | **325 passed** (was 322) |
| `ruff check .` | **All checks passed** |
| `git diff --check` | exit 0 |

## Live verification

The real app was started on `127.0.0.1:8012` with a temporary database outside
the repository:

| Request | Result |
|---|---|
| `GET /admin` | **200**, `text/html; charset=utf-8` |
| `GET /admin/unanswered` | **200**, `text/html; charset=utf-8` |
| HTML comparison | Identical |
| Page title | `<title>Unanswered questions — Ask Zalvantic</title>` |
| Unanswered total | `Total unanswered: <strong>0</strong>` |

The server was stopped and temporary files were removed.

## Remaining manual verification

- Open `http://127.0.0.1:8000/admin` in a browser against the running local
  service to confirm the visual page.
- Optionally confirm `/admin/unanswered` still opens.
- Docker container access was not re-run (no Docker runtime installed); the
  route change is application-level and the existing Docker admin instructions
  still apply.
