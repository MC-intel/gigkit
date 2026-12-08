# csv-automation fix plan (issue #24)

Phases 1 (triage) and 2 (silent corruption: #1, #2) are complete. Phase 3 (remaining crashes)
fixed #5 and #6.

| Finding | State of the code |
|---|---|
| #1 encoding per file | Fixed |
| #2 UTF-16 | Fixed |
| #3 wrong separator | **Open:** decided, not built. Can still exit 0 with one column |
| #4 space before a quote | **Open:** decided, not built. Can still exit 0 with broken values |
| #5 bad `--report` path | Fixed |
| #6 `._name.csv` files | Fixed |
| #7 totals | **Open:** not decided, not built. The Standard package promise is not met |

Tested: 29 template tests and 90 repository tests pass (Python 3.12 only). The "Seen" notes and
the ranking table describe the code before any fix.

**Rule from phase 2: no new command line options.** Buyers are non-programmers: the program
handles a case by itself or stops with a clear message. Existing options stay. This changes
sections 1, 4 and 6 and the implementation notes. The ranking and the decisions for findings
#3 and #4 stand (#3's message names the existing `--delimiter` option).

Template: `gigkit/templates/csv-automation/files/`.

All seven findings reproduced on Python 3.12.16 before any fix. The 14 tests that existed then
passed, so none of these cases was covered.

## Ranking

Order: wrong data reported as success, then a missing paid feature, then runs that fail.

| Rank | Finding | What the buyer got before any fix | Silent? |
|---|---|---|---|
| 1 | #1 one encoding for all files | Garbled names and split columns, exit 0 | Yes |
| 2 | #3 wrong separator | Everything in one column, exit 0 | Yes |
| 3 | #4 space before a quote | Broken values and stray quotes | Sometimes |
| 4 | #7 no totals | Standard package promise not met | Visible |
| 5 | #6 `._name.csv` files | Run stops; the suggested flag then gives garbage | With the flag |
| 6 | #2 UTF-16 input | NUL-filled garbage, exit 0 | With the flag |
| 7 | #5 bad `--report` path | Run "fails" but `merged.csv` was replaced | No |

The ranking is a judgement about how often a buyer will meet each case; I have no usage data.

## 1. Finding #1: `--encoding` applies to every file

**Seen:** a UTF-8 BOM file plus a cp1252 file stops without the flag and suggests
`--encoding cp1252`. With the flag: exit 0, `Zoë` becomes `ZoÃ«`, and the BOM turns the first
header into `ï»¿name`, so `name` ends up as two columns.

**Fixed:** the encoding is decided for each file.
1. A file with a UTF-8 byte order mark is read as UTF-8, never as anything else.
2. Otherwise try UTF-8.
3. Only if that fails, use the existing `--encoding`, if given. Otherwise stop.

The program does not fall back to cp1252 by itself: cp1252 reads almost any bytes, so a file in
another encoding would be garbled silently. The stop message tells the buyer to save the file as
"CSV UTF-8" and no longer suggests a flag.

Also stop, instead of using `--encoding`, when a file that is not valid UTF-8 contains some
UTF-8 characters (mixed encodings). Refuse `--encoding` values for UTF-16 and UTF-32. List the
encoding used for each file in the report.

**Limits:** a non-UTF-8 file whose bytes are all valid UTF-8 is read as UTF-8 (unlikely). A wrong
`--encoding` (cp1252 for a cp1250 file) cannot be detected. Re-saving in Excel can change dates,
long numbers and leading zeros; the README warns about this.

## 2. Finding #3: semicolon file without `--delimiter ";"`

**Seen:** exit 0 with the single column `name;city`. With decimal commas (`Sam;1,50`) it stops,
but with a misleading "value in a column without a header" message.

**Decision (phase 1): never guess or convert; stop and say what to do.**

Rule, checked for every file before its rows are read: if the header gives one column with the
separator in use, but two or more when split by `,`, `;` or tab (quotes respected), stop and
write nothing. The message names the file and the `--delimiter` to try, and says that all files
in one run must use the same separator.

- The rule applies **also when `--delimiter` is given**. This replaces the earlier proposal that
  an explicit `--delimiter` accepts the header as written. That was wrong: with a semicolon file
  and a comma file in one folder, `--delimiter ";"` exits 0 and puts the comma file in one column.
- A real one-column file whose name contains a separator works if the header is quoted
  (`"Last, First"`). The message and README say so.

Options considered:

| Option | Verdict |
|---|---|
| A. Stop with a message | **Chosen** |
| B. Detect the separator, convert, and say so | Rejected: still a guess, and a note is easy to miss |
| C. Warn but write the results | Rejected: leaves wrong result files |
| D. Require `--delimiter` on every run | Rejected: burdens comma users, and does not catch a wrong choice |

**Limit:** when the wrong separator still gives two or more header columns (`Name;Price, EUR`
read with commas), the file is not caught.

## 3. Finding #4: space before a quoted value

**Seen:** the exact example `1, "a, b"` under a two-column header stops with an unrelated
message. With a spare column (`id,x,note`) it exits 0 and writes `"a` and `b"`. A header
`id, "note"` keeps the quotes in the column name.

**Decision (phase 1): read with `skipinitialspace=True`.**
Checked: gives `a, b`; empty tab fields are kept. Do not enable it when the delimiter is a
space, because it would merge empty columns.

Behaviour changes to document and test:
- `1, "Hello"` gives `Hello`; today the quotes are kept as part of the value.
- `1, "Big" box` and `1, "a" ` (space after the closing quote) are read today with the quotes
  kept; they will stop with an error. The message must say, in plain words, to check the quotes
  on that line.
- `1, 12" ruler` is unchanged after trimming.

Options considered:

| Option | Verdict |
|---|---|
| A. `skipinitialspace=True` | **Chosen:** standard library, reads the common case correctly |
| B. Stop whenever a space precedes a quote | Rejected: the buyer must hand-edit files whose meaning is clear |
| C. Rewrite the text before parsing | Rejected: can damage quoted values that span lines |
| D. Document it only | Rejected: wrong output stays silent |

## 4. Finding #7: no column totals

**Seen:** the report has row counts and empty-value counts only. `gigkit/packages.json` promises
"counts and totals" for Standard.

**Revised in phase 2:** the earlier `--total` and `--decimal` options are withdrawn.

**Proposed, not yet decided:** a list `TOTAL_COLUMNS` at the top of `merge_csv.py`, filled in by
the seller when tailoring the template to the buyer's files (set to `Quantity` for the sample).
The buyer types nothing. The report shows each total, using `Decimal`.
- Stop, writing nothing, if a listed column is missing or a value is not a plain number with a
  `.` decimal point. Name the file and row. Reject `NaN`, `Infinity`, `1_000`, `1e3`, decimal
  commas, thousands separators and currency signs.
- Alternative: total every column whose values are all numbers. Not preferred, because it adds up
  order numbers and postcodes.

**Note:** totals are taken after duplicate removal, so two real but identical rows count once.
The README already says repeats are kept once; add that this affects totals.

## 5. Finding #6: `._name.csv` stops the run

**Seen:** the macOS metadata file stops the run. With `--encoding cp1252` it exits 0 and merges
the binary content as a column.

**Fixed:** when expanding a folder, a file is skipped if its name starts with `._` **and** its
contents start with the macOS metadata signature. The report lists skipped names. A real CSV
file with such a name is still read. A folder holding only metadata files stops with
"no .csv files". A metadata file named directly stops at the NUL check (item 6).

## 6. Finding #2: UTF-16 input

**Seen:** stops without the flag; with `--encoding cp1252`, exit 0 and NUL-filled output.

**Fixed (revised in phase 2):** stop on UTF-16 and UTF-32 (by byte order mark) and on any file containing
a NUL byte (UTF-16 without a mark, or not a text file), whatever `--encoding` says. The message
says to save the file as "CSV UTF-8".

The earlier proposal to read UTF-16 is withdrawn. Excel's UTF-16 export is tab-separated, and
until #3 is fixed it would merge as one column with exit 0.

## 7. Finding #5: bad `--report` path

**Seen:** `--report` pointing at a folder exits 1, but `merged.csv` has already been written,
replacing any earlier one.

**Fixed:** both results are prepared in temporary folders beside their targets, with copies of
any earlier results, and only then moved into place. If a move fails, results already moved are
put back (or removed if there were none). The run stops before writing if a target is a folder,
read-only or not an ordinary file. Links are written through and file permissions are kept.

Changes in behaviour: a device such as `/dev/null` is no longer accepted as a target, and the
folder holding a result must be writable.

**Limits:** a power cut or forced stop between the two moves can leave one new file, and a
temporary `.merge-...` folder. If putting an earlier result back also fails, the message says
where the copy is. A locked file was tested by simulation, not on Windows.

## Implementation notes

- Remaining: #3, #4 (decisions above), then #7 once decided. When #3 and #4 are built, remove
  the matching warnings under "Check your result" in the template README.
- Add a test for each case, and run the sample and the repository tests (`tests/` at the root).
- No new options. Changed meaning: `--encoding` applies only to files that are not UTF-8.
