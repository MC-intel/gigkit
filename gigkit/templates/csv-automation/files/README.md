# CSV merge and cleanup

Merges several CSV files into one clean file and writes a summary report.

- Columns are matched by header name, ignoring capital letters and extra spaces. The merged
  file has every column found; a value is left empty where a file did not have that column.
- Spaces around headers and values are removed.
- Blank rows are removed.
- Rows that are identical after this cleaning are kept once, including repeats within one file.
  Totals count them once too, even if they were two real entries (say, the same item sold twice
  with nothing to tell the sales apart).
- A space between the separator and a quote, as in `1, "red, large"`, is ignored.
- Your original files are not changed.

## What you need
Python 3.10 or newer, from https://www.python.org/downloads/. Nothing else to install.
Unzip the delivery, then open a terminal in the folder that contains `merge_csv.py`.

## Run it on the sample

Windows (PowerShell or Command Prompt):

    py merge_csv.py sample

Mac (Terminal):

    python3 merge_csv.py sample

Linux:

    python3 merge_csv.py sample

This writes `output/merged.csv` (the data) and `output/report.txt` (what was read, removed and
written). Running it again replaces both. If a run stops with an error, results from an earlier
run stay as they were, so do not mistake them for new ones.

## Totals
The report adds up the columns named in `TOTAL_COLUMNS`, near the top of `merge_csv.py`. As
delivered for the sample, that is `Quantity`. If your columns are different, ask your seller to
set the list.

- Every file must have each of these columns, or the program stops.
- Empty values are not added; the report says how many there were.
- Accepted: numbers such as `1234.50`, with a point for decimals. A leading `-` or `+`, a `$`,
  and commas between thousands are fine (`-$1,234.50`). In a file separated by commas, a value
  with commas inside must be in quotes.
- Anything else stops the run, for example `1,50`, `€5` or `N/A`.
- In files not separated by commas, `1,234` and `1.234` also stop the run: in European notation
  they mean something else than in English notation. Write `1234` for a whole number, or
  `1.2340` for a decimal.

## Use your own files
Give a folder of `.csv` files, or list the files one by one, in place of `sample`. Put quotes
around a path that has spaces. Files are merged in the order given; inside a folder, in name
order. Every file needs a header row as its first line. Hidden `._` files that a Mac adds to
folders are skipped, and the report lists them.

Options:

- `-o FILE` and `--report FILE` choose where to write the results.
- `--delimiter ";"` for files separated by semicolons (`--delimiter tab` for tabs). The merged
  file uses the same separator.
- `--encoding cp1252` for older Western European Excel files that are not UTF-8. It is used only
  for the files that are not UTF-8. With the wrong encoding, letters come out wrong without any
  warning, so check names with accents. Saving the file as "CSV UTF-8" is safer.
- `--help` shows all options.

The program stops with a message, without writing results, if it finds a file it cannot merge:
for example a value in a column that has no header, the same column name twice, a header that
shows the wrong separator, or a quote that is not closed properly. If a file really has only one
column and its name contains a comma, semicolon or tab, put the name in quotes. It also stops
if a result cannot be saved, for example because it is read-only or open in a program that locks
it.

If a message says a file is not UTF-8, is UTF-16 or mixes encodings, open it in your
spreadsheet program, save a copy as "CSV UTF-8", and use the copy. Check dates, long numbers and codes that start with 0:
a spreadsheet program may change them when saving. The report shows how each file was read.

## Check your result
All files in one run must use the same separator. The program notices a wrong one when the
header line stays in one column and would split at a comma, semicolon or tab. It does not notice
it if the header splits anyway (`Name;Price, EUR` read with commas), or if the file uses another
character such as `|`.

In a file separated by commas, totals read `1,234` as one thousand two hundred and thirty-four
and `1.234` as a little over one. If your numbers are written the European way, check the totals.

Open `merged.csv` and check that the columns and a few rows look right.

## Check that it works
Windows: `py -m unittest discover -s tests -v`

Mac and Linux: `python3 -m unittest discover -s tests -v`

The last line should say `OK`.
