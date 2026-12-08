# CLAUDE.md - Server

FastAPI backend in a single file, `main.py` (routes, Pydantic models, filter helpers). Run `uv run python main.py` from `server/` (port 8001, docs at `/docs`). Repo-wide rules and commands are in the root `CLAUDE.md`.

- **Data**: `mock_data.py` loads `data/*.json` once at import into module-level lists. Endpoints read them directly; nothing is written back, and JSON edits need a restart
- **Filters**: reuse `apply_filters` (warehouse exact match; category and status case-insensitive) and `filter_by_month` (`YYYY-MM` or a `QUARTER_MAP` key, 2025 only). Skip a filter when it is `None` or `'all'`, as the client sends `'all'` by default
- **Models**: list endpoints declare `response_model`, so a JSON field missing from the Pydantic model is silently dropped from the response. Update the model in `main.py` when the data changes. `/api/dashboard/summary`, `/api/spending/*` and `/api/reports/*` return plain dicts
- **Not found**: `raise HTTPException(status_code=404, detail="...")`, as in `/api/inventory/{id}`
- **Tests**: `tests/backend/` covers every endpoint except `/api/orders/{id}` and `/api/reports/*`. Add or update tests with a new endpoint or filter (see the `backend-api-test` skill)
