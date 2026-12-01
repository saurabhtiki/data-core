# data-core
Shared package (no screens): load CSV / Excel / JSON into a private in-memory DuckDB per user (`DataStore`), and Excel-like formulas (`formula.py`, `frames.py` for pandas). Used by Transform Data; My Insights will switch to it in its Phase 4. Shared rules: `../CLAUDE.md`.
Code here was copied from `My-insights/my_insights` (loading, json_loading, uploads, formula). Keep both in step until My Insights imports from here, except Phase 2 (`preview_file`, `header_row` / `skip_bottom`, `BLANK_WORDS`, `fixes`): that is data-core only, and My Insights gets it when it switches over in its Phase 4.

# Current phase
Phase 2 done (`docs/plan.md`): skip title / total rows (`preview_file`, `header_row`, `skip_bottom`), `BLANK_WORDS`, and `fixes` (N/A → blank / 0), on top of Phase 1 (DataStore, loaders, formulas, `databases`, `api_fetch`); 191 tests.
