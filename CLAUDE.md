# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Factory Inventory Management System Demo with GitHub integration - Full-stack application with Vue 3 frontend, Python FastAPI backend, and in-memory mock data (no database).

> ⚠️ **This repository and any fork you create are PUBLIC.** Do not commit credentials, internal hostnames, or private registry URLs. `client/.npmrc` pins the public npm registry and `client/package-lock.json` is gitignored to prevent locally-configured registries from leaking into commits — leave both in place.

## Critical Tool Usage Rules

### Subagents
Use the Task tool with these specialized subagents for appropriate tasks:

- **vue-expert**: Use for Vue 3 frontend features, UI components, styling, and client-side functionality
  - Examples: Creating components, fixing reactivity issues, performance optimization, complex state management
  - **MANDATORY RULE: ANY time you need to create or significantly modify a .vue file, you MUST delegate to vue-expert**
- **code-reviewer**: Use after writing significant code to review quality and best practices
- **Explore**: Use for understanding codebase structure, searching for patterns, or answering questions about how components work
- **general-purpose**: Use for complex multi-step tasks or when other agents don't fit

### Skills
- **backend-api-test** skill: Use when writing or modifying tests in `tests/backend` directory with pytest and FastAPI TestClient

### MCP Tools
- **ALWAYS use GitHub MCP tools** (`mcp__github__*`) for ALL GitHub operations
  - Exception: Local branches only - use `git checkout -b` instead of `mcp__github__create_branch`
- **ALWAYS use Playwright MCP tools** (`mcp__playwright__*`) for browser testing
  - Test against: `http://localhost:3000` (frontend), `http://localhost:8001` (API)

## Stack
- **Frontend**: Vue 3 + Composition API + Vite (port 3000)
- **Backend**: Python FastAPI (port 8001)
- **Data**: JSON files in `server/data/` loaded via `server/mock_data.py`

## Commands

```bash
# Backend (first run: uv venv && uv sync)
cd server && uv run python main.py      # http://localhost:8001, docs at /docs

# Frontend
cd client && npm install && npm run dev  # http://localhost:3000
cd client && npm run build               # output: client/dist/

# Backend tests (tests/ has no pyproject; it reuses server's venv)
cd tests && uv run pytest
cd tests && uv run pytest backend/test_inventory.py::TestInventoryEndpoints::test_get_all_inventory
```

- `scripts/start.sh` / `stop.sh` are bash-only (macOS/Linux). On Windows, run backend and frontend in two terminals.
- No linter, formatter or frontend test runner is configured.
- `tests/backend/conftest.py` puts `server/` on `sys.path` and imports `main.app` directly; tests need no running server.

## Key Patterns

**Filter System**: 4 filters (Time Period, Warehouse, Category, Order Status) apply to all data via query params
**Data Flow**: Vue filters → `client/src/api.js` → FastAPI → In-memory filtering → Pydantic validation → Computed properties
**Reactivity**: Raw data in refs (`allOrders`, `inventoryItems`), derived data in computed properties
**Shared state**: `client/src/composables/` hold module-level refs (singletons): `useFilters` (filter state shared by every view), `useI18n` (en/ja from `client/src/locales/`, persisted in localStorage), `useAuth`
**Vue style is mixed**: views and `App.vue` use `export default { setup() }`; components use `<script setup>`. Follow the style of the file you edit
**Server filtering**: `apply_filters` and `filter_by_month` in `server/main.py`. `'all'` or missing means no filter. `month` takes `YYYY-MM` or a quarter key from `QUARTER_MAP` (`Q1-2025`…`Q4-2025`, 2025 only). Data is loaded once at import by `server/mock_data.py`, so JSON edits need a server restart

## API Endpoints
- `GET /api/inventory`, `/api/inventory/{id}` - Filters: warehouse, category
- `GET /api/orders`, `/api/orders/{id}` - Filters: warehouse, category, status, month
- `GET /api/dashboard/summary` - All filters
- `GET /api/demand`, `/api/backlog` - No filters
- `GET /api/spending/*` - Summary, monthly, categories, transactions
- `GET /api/reports/quarterly`, `/api/reports/monthly-trends` - All filters
- `GET|POST /api/restocking-orders` - Orders from the Restocking tab, held in memory (lost on restart). Prices and lead times come from `demand_forecasts.json`, never from the request

## Known Gaps (code as it stands)
- `client/src/api.js` calls `/api/tasks` (GET/POST/PATCH/DELETE) and `/api/purchase-orders`, which the server does not define: they return 404. `server/data/purchase_orders.json` and the `PurchaseOrder` models exist but are not wired to routes
- `views/Backlog.vue` exists but has no route in `client/src/main.js`
- `tests/README.md` lists 51 tests and `test_orders.py`; the file is missing and the suite has 40 tests
- `.claude/hooks/post-tool-use.sh` is not registered in any settings file, so it does not run (its README says otherwise)

## Common Issues
1. Use unique keys in v-for (not `index`) - use `sku`, `month`, etc.
2. Validate dates before `.getMonth()` calls
3. Update Pydantic models when changing JSON data structure
4. Inventory filters don't support month (no time dimension)
5. Revenue goals: $800K/month single, $9.6M YTD all months

## File Locations
- Views: `client/src/views/*.vue`
- API Client: `client/src/api.js`
- Backend: `server/main.py`, `server/mock_data.py`
- Data: `server/data/*.json`
- Styles: `client/src/App.vue`

## Design System
- Colors: Slate/gray (#0f172a, #64748b, #e2e8f0)
- Status: green/blue/yellow/red
- Charts: Custom SVG, CSS Grid for layouts
- No emojis in UI
