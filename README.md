# data-core

Shared building blocks for the Django data apps (Transform Data, My Insights):

- `store.DataStore` — one user's private in-memory DuckDB (no disk), `StoreRegistry` keeps one per session.
- `loading.load_file(store, name, bytes)` — CSV / XLSX / JSON(L) → typed tables, with plain-words errors (`UploadRejected`).
  - `keep_text=True`: no type guessing, so every column stays text as typed (code `1.10` stays `1.10`). Each table also gets a `_file_row` column (`loading.FILE_ROW`) with the row's number in the file, counting the header:
    - Excel: the real sheet row.
    - JSON: the record number + 1.
    - CSV: blank lines are not counted.

    Used by FinData, which applies its own column types.
- `formula.compile_formula` — Excel-like formulas (`[Sales] - [Cost]`, `IF`, `ROUND`, `YEAR` …) turned into safe SQL.
- `frames` — dataset → pandas, and `add_formula_column(frame, "Profit", "[Sales] - [Cost]")`.

Settings: `DATA_CORE = {"MAX_FILE_MB": 20, "MAX_ROWS": 500_000, "SESSION_MEMORY_MB": 150, "TOTAL_MEMORY_MB": 350}`.

Tests: `uv run pytest`
