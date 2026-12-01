# data-core

Shared building blocks for the Django data apps (Transform Data, My Insights):

- `store.DataStore` — one user's private in-memory DuckDB (no disk), `StoreRegistry` keeps one per session.
- `loading.load_file(store, name, bytes)` — CSV / XLSX / JSON(L) → typed tables, with plain-words errors (`UploadRejected`).
  - `keep_text=True`: no type guessing, so every column stays text as typed (code `1.10` stays `1.10`). Each table also gets a `_file_row` column (`loading.FILE_ROW`) with the row's number in the file, counting the header:
    - Excel: the real sheet row.
    - JSON: the record number + 1.
    - CSV: blank lines are not counted.

    Used by FinData, which applies its own column types.
  - Skip title rows and summary rows: `header_row` (the header's row number) and `skip_bottom` (non-blank rows to drop at the end). CSV takes plain numbers (`header_row=4, skip_bottom=1`); Excel is always per sheet (`header_row={"Data": 4}, skip_bottom={"Data": 1}`). Works with `keep_text` too.
- `loading.preview_file(store, name, bytes)` — the first 20 and last 5 non-blank rows of a CSV or each Excel sheet, with the row numbers `header_row` / `skip_bottom` use, and a `suggested_header`. Nothing is kept.
- `fixes` — for a column load_file flagged as mixed (mostly numbers / dates, plus odd values like `N/A`): `bad_values(store, dataset, "Amount")` → `[("N/A", 15), ("-", 3)]`, and `convert_column(store, dataset, "Amount", bad_values="blank" | "zero")` turns it into a number / date column in place (`FixRejected` on a problem).
- `formula.compile_formula` — Excel-like formulas (`[Sales] - [Cost]`, `IF`, `ROUND`, `YEAR` …) turned into safe SQL.
- `databases` — read rows from a SQLite file (`open_sqlite`) or a live PostgreSQL / MySQL server (`reading(Server, Limits)`), read-only, with time and row limits and plain-words errors. Rows keep the database's own values (Decimal, date …). Drivers are extras: `data-core[postgres]`, `data-core[mysql]`. Moved from My Insights' `db_connect` / `db_loading`.
- `frames` — dataset → pandas, and `add_formula_column(frame, "Profit", "[Sales] - [Cost]")`.

Settings: `DATA_CORE = {"MAX_FILE_MB": 20, "MAX_ROWS": 500_000, "SESSION_MEMORY_MB": 150, "TOTAL_MEMORY_MB": 350}`.
`"BLANK_WORDS": ["NA", "N/A", "-"]` (off by default) reads those values as blank when types are guessed; never with `keep_text`.

Tests: `uv run pytest`
