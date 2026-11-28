# CSV merge and cleanup

Merges several CSV files into one clean file and writes a summary report.

- Columns are matched by header name, ignoring capital letters and extra spaces. The merged
  file has every column found; a value is left empty where a file did not have that column.
- Spaces around headers and values are removed.
- Blank rows are removed.
- Rows that are identical after this cleaning are kept once, including repeats within one file.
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
written). Running it again replaces both.

## Use your own files
Give a folder of `.csv` files, or list the files one by one, in place of `sample`. Put quotes
around a path that has spaces. Files are merged in the order given; inside a folder, in name
order. Every file needs a header row as its first line.

Options:

- `-o FILE` and `--report FILE` choose where to write the results.
- `--delimiter ";"` for files separated by semicolons (`--delimiter tab` for tabs). The merged
  file uses the same separator.
- `--encoding cp1252` if you are told a file is not UTF-8 (common for files saved by Excel).
- `--help` shows all options.

The program stops with a message, without writing results, if a file cannot be merged safely:
for example a value in a column that has no header, or the same column name twice.

## Check that it works
Windows: `py -m unittest discover -s tests -v`

Mac and Linux: `python3 -m unittest discover -s tests -v`

The last line should say `OK`.
