# data-core
Shared package (no screens): load CSV / Excel / JSON into a private in-memory DuckDB per user (`DataStore`), and Excel-like formulas (`formula.py`, `frames.py` for pandas). Used by Transform Data; My Insights will switch to it in its Phase 4. Shared rules: `../CLAUDE.md`.
Code here was copied from `My-insights/my_insights` (loading, json_loading, uploads, formula). Keep both in step until My Insights imports from here.

# Current phase
Phase 1 done (DataStore + file loaders + formulas), plus `load_file(keep_text=True, rows_at=)`, `databases` (SQLite / Postgres / MySQL, read-only) and `api_fetch` (JSON from a web API, moved from My Insights' api_import) for FinData; 154 tests (incl. edge cases in `tests/test_edge_cases.py`).
