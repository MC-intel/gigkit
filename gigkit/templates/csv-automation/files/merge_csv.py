"""Merge CSV files into one clean CSV and write a summary report.

Cleaning: spaces around headers and values are removed, blank rows and exact
duplicate rows are dropped, and columns are matched by header name (ignoring
case and extra spaces).
"""

import argparse
import csv
import sys
from pathlib import Path


class InputError(Exception):
    """A problem with the files given, to report without a traceback."""


def find_inputs(paths):
    """Expand folders into their .csv files, keeping the order given."""
    found = []
    for path in paths:
        if path.is_dir():
            inside = sorted(item for item in path.iterdir()
                            if item.suffix.lower() == ".csv" and item.is_file())
            if not inside:
                raise InputError(f"no .csv files in {path}")
            found += inside
        else:
            found.append(path)
    return found


def read_csv(path, delimiter=",", encoding="utf-8-sig"):
    """Return the rows of a file as lists of trimmed values, header first."""
    try:
        with path.open(newline="", encoding=encoding) as handle:
            reader = csv.reader(handle, delimiter=delimiter, strict=True)
            rows = [[value.strip() for value in row] for row in reader]
    except UnicodeError:
        raise InputError(f"{path} is not {encoding} text; try --encoding cp1252") from None
    except csv.Error as exc:
        raise InputError(f"{path}: line {reader.line_num}: {exc}") from None
    if not rows or not any(rows[0]):
        raise InputError(f"{path}: the first line must be a header row")
    return rows


def merge(paths, delimiter=",", encoding="utf-8-sig"):
    """Return (columns, rows, stats). Raise InputError rather than lose data."""
    columns = {}  # matching key -> header as first seen
    records, seen = [], set()
    stats = {"files": [], "blank": 0, "duplicates": 0}
    for path in paths:
        header, *body = read_csv(path, delimiter, encoding)
        keys = []
        for name in header:
            name = " ".join(name.split())
            key = name.casefold()
            if key:
                if key in keys:
                    raise InputError(f"{path}: column {name!r} appears twice")
                columns.setdefault(key, name)
            keys.append(key)
        stats["files"].append((path.name, len(body)))
        for number, row in enumerate(body, start=2):
            if not any(row):
                stats["blank"] += 1
                continue
            # A value with no column name above it has nowhere to go.
            if any(row[len(keys):]) or any(v and not k for k, v in zip(keys, row)):
                raise InputError(
                    f"{path}: row {number} has a value in a column without a header")
            record = {key: value for key, value in zip(keys, row) if key and value}
            identity = frozenset(record.items())
            if identity in seen:
                stats["duplicates"] += 1
                continue
            seen.add(identity)
            records.append(record)
    rows = [[record.get(key, "") for key in columns] for record in records]
    return list(columns.values()), rows, stats


def build_report(columns, rows, stats):
    lines = ["CSV merge report", "", f"Files read: {len(stats['files'])}"]
    lines += [f"  {name}: {count} data rows" for name, count in stats["files"]]
    lines += ["",
              f"Rows read: {sum(count for _, count in stats['files'])}",
              f"Blank rows removed: {stats['blank']}",
              f"Duplicate rows removed: {stats['duplicates']}",
              f"Rows written: {len(rows)}",
              "",
              f"Columns: {len(columns)}"]
    for index, name in enumerate(columns):
        empty = sum(1 for row in rows if not row[index])
        lines.append(f"  {name}: {empty} empty values")
    return "\n".join(lines) + "\n"


def same_file(first, second):
    if first.exists() and second.exists():
        return first.samefile(second)
    return first.resolve() == second.resolve()


def single_character(value):
    value = "\t" if value in ("\\t", "tab") else value
    if len(value) != 1 or value in '"\r\n':
        raise argparse.ArgumentTypeError("must be one character, or 'tab'")
    return value


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("inputs", nargs="+", type=Path,
                        help="CSV files, or folders holding them")
    parser.add_argument("-o", "--output", type=Path,
                        default=Path("output/merged.csv"),
                        help="merged CSV to write (default: %(default)s)")
    parser.add_argument("--report", type=Path, default=Path("output/report.txt"),
                        help="report to write (default: %(default)s)")
    parser.add_argument("--delimiter", type=single_character, default=",",
                        help="column separator, e.g. ';' or tab (default: comma)")
    parser.add_argument("--encoding", default="utf-8-sig",
                        help="encoding of the input files (default: UTF-8)")
    args = parser.parse_args(argv)

    try:
        paths = find_inputs(args.inputs)
        if same_file(args.output, args.report):
            raise InputError("--output and --report must be different files")
        for target in (args.output, args.report):
            if any(same_file(target, path) for path in paths):
                raise InputError(f"{target} is an input file; choose another place")
        columns, rows, stats = merge(paths, args.delimiter, args.encoding)
        for target in (args.output, args.report):
            target.parent.mkdir(parents=True, exist_ok=True)
        # The byte order mark lets Excel recognise UTF-8.
        with args.output.open("w", newline="", encoding="utf-8-sig") as handle:
            writer = csv.writer(handle, delimiter=args.delimiter)
            writer.writerow(columns)
            writer.writerows(rows)
        args.report.write_text(build_report(columns, rows, stats), encoding="utf-8")
    except (InputError, OSError, LookupError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"Wrote {len(rows)} rows to {args.output}; report in {args.report}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
