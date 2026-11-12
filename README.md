# data-core

Shared building blocks for the Django data apps (Transform Data, My Insights):

- `store.DataStore` — one user's private in-memory DuckDB (no disk), `StoreRegistry` keeps one per session.
- `loading.load_file(store, name, bytes)` — CSV / XLSX / JSON(L) → typed tables, with plain-words errors (`UploadRejected`).
- `formula.compile_formula` — Excel-like formulas (`[Sales] - [Cost]`, `IF`, `ROUND`, `YEAR` …) turned into safe SQL.
- `frames` — dataset → pandas, and `add_formula_column(frame, "Profit", "[Sales] - [Cost]")`.

Settings: `DATA_CORE = {"MAX_FILE_MB": 20, "MAX_ROWS": 500_000, "SESSION_MEMORY_MB": 150, "TOTAL_MEMORY_MB": 350}`.

Tests: `uv run pytest`
