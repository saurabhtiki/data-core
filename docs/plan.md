# Phase 2 plan: skip extra rows, fix "N/A" values

Status: **built and tested** (`tests/test_rows_and_fixes.py`). Note: CSV row numbers skip blank
lines (as `_file_row` already did), so the preview's row numbers are the ones to use.

## Why
Real files are messy:

| Row | A | B | C |
|---|---|---|---|
| 1 | ABC Ltd – Ledger Report | | |
| 2 | Period: Apr–Mar 2026 | | |
| 3 | | | |
| 4 | Date | Account | Amount |
| 5 | 01-04-2026 | Cash | 500 |
| 6 | 02-04-2026 | Bank | N/A |
| 7 | Total | | 500 |

Today:
- Row 1 is taken as the header, so the file is refused ("Column B has data but no name").
- Row 7 (Total) would be loaded as data, which doubles any sum.
- `N/A` turns the whole Amount column into text, so it can't be summed.

## What we build

### 1. Preview before loading — `preview_file(store, file_name, data)`
- Returns, for each sheet (a CSV counts as one sheet), the **first 20** and **last 5** non-blank
  rows, each with its **row number**.
- Also returns a **suggested header row**: the first row where most columns are filled
  **and** most cells are text (column names are rarely numbers). Example above → row 4.
  A top row like `2026, 2027, 2028` is not suggested.
- Nothing is kept in the store. Row numbers are the same ones `load_file` uses, so whatever
  the user picks in the preview matches the real load.

### 2. Two new options on `load_file`
- `header_row=4` → row 4 is the header, everything above it is ignored.
  Default `None` = today's rule (first non-blank row), so nothing that works now changes.
- `skip_bottom=1` → drop the last 1 non-blank row (the Total).
  We count from the bottom because next month's file may be longer, while the summary rows
  usually stay the same.
- **CSV:** a plain number, `header_row=4, skip_bottom=1`.
- **Excel:** always per sheet, even with one sheet: `header_row={"Data": 4}, skip_bottom={"Data": 1, "Summary": 2}`.
  Each sheet's two options are independent; a sheet not in the list keeps today's rule.
  A plain number on an Excel file is refused: "This is an Excel file — say which sheet, e.g. {"Data": 4}."
- A sheet name not in the file is refused: "There is no sheet “Dta”. Sheets in this file: Summary, Data."
- Works the same with `keep_text=True`; `_file_row` still shows the real row in the file.
- A wrong value gives a clear message, e.g. "Row 40 is past the end of the file (it has 25 rows)"
  or "Skipping 30 rows from the bottom leaves no data rows."

### 3. Fix "mostly numbers / dates" columns — after loading
Only for tables where data-core guessed the types (Transform Data, My Insights).
FinData (`keep_text=True`) knows its own column types and does its own check.
- `bad_values(store, dataset, column)` → each value that doesn't fit, with how often it appears:
  `[("N/A", 15), ("-", 3)]`. The screen shows these so the user knows exactly what will change.
- `convert_column(store, dataset, column, bad_values="blank" | "zero")`:
  changes the column inside the store to number (or date) and updates its profile
  (kind, blanks, samples, no longer flagged). No re-upload needed.
  - `"blank"` is the recommended default. With 100, N/A, 200: blank → average 150; zero → 100.
  - `"zero"` is offered for numbers only (a date can't be 0).
- The column profile gets one new field, `mixed_kind` ("number" / "date" / "boolean"), so the
  screen knows what the column can be turned into.

### 4. Optional setting `BLANK_WORDS`
- e.g. `DATA_CORE = {"BLANK_WORDS": ["NA", "N/A", "-", "nil"]}` → those values become blank
  as soon as the file is loaded, with no question.
- Default: empty list (off). In some apps "NA" means North America, so each app decides.
- Capitals and spaces don't matter: ` n/a ` matches `N/A`.
- Not used with `keep_text=True` ("exactly as typed"): there `N/A` still arrives as `N/A`.

## Not in this phase
- Screens (FinData / Transform Data build them; data-core has none).
- Saving a user's choices for the next monthly upload (the host app saves them and passes the
  same options again).
- "Stop at the row that starts with Total" rules.

## Tests (written before moving on)
| Test | Example | Expected |
|---|---|---|
| Preview shows top and bottom rows with row numbers | the ledger file above | rows 1, 2, 4–7 shown; suggested header = 4 |
| Header row picked by number (CSV and Excel) | `header_row=4` | columns Date, Account, Amount |
| Rows above the header are ignored even if they have many cells | title spread over A1:C1 | not part of the data |
| Header row past the end / on a blank row | `header_row=99`, `header_row=3` | clear message |
| Skip bottom rows | `skip_bottom=1` | Total row gone, 2 rows left |
| Skip too many | `skip_bottom=5` with 2 rows | "leaves no data rows" |
| Both options together, with keep_text | `header_row=4, skip_bottom=1, keep_text=True` | `_file_row` still shows real rows 5, 6 |
| Type guessing ignores skipped rows | Total row skipped | Date column is a real date |
| Bad value list with counts | N/A ×2, - ×1 | `[("N/A", 2), ("-", 1)]` |
| Convert with blank | 100, N/A, 200 | number column: 100, blank, 200 |
| Convert with zero | 100, N/A, 200 | 100, 0, 200 |
| Convert a date column | 01-04-2026, pending | date column, pending → blank |
| Zero refused for dates | `bad_values="zero"` on dates | clear message |
| Convert a column that isn't flagged | a plain text column | clear message, nothing changes |
| BLANK_WORDS on | `["N/A"]`, values 5, n/a | number column: 5, blank |
| BLANK_WORDS off (default) | same file | text column, flagged as today |
| Suggested header skips a numbers-only row | top row `2026, 2027` | not suggested |
| Excel options per sheet | `header_row={"Data": 4}`, Summary not listed | Data from row 4, Summary as today |
| Plain number on an Excel file | `header_row=4` on .xlsx | "say which sheet" message |
| Unknown sheet name | `{"Dta": 4}` | message lists the real sheets |
| BLANK_WORDS ignored with keep_text | `["N/A"]`, keep_text | value stays `N/A` |

## Decisions (grill-me, 2026-12-01)
1. Excel options are **per sheet only** (`{"Data": 4}`), even for one sheet; CSV takes a plain number.
2. `skip_bottom` uses the same form; each sheet's options are independent.
3. Unknown sheet name → refused, listing the real sheets.
4. N/A fix (`bad_values` / `convert_column`) only for guessed-type tables; FinData does its own.
5. `BLANK_WORDS` is off by default and never applies to `keep_text` loads.
6. `header_row` / `skip_bottom` work with `keep_text` too.
7. Suggested header row = first row mostly filled **and** mostly text.
8. My Insights' copy waits for its Phase 4 switch to data-core.
