"""Merge CSV files into one clean CSV and write a summary report.

Cleaning: spaces around headers and values are removed, blank rows and exact
duplicate rows are dropped, and columns are matched by header name (ignoring
case and extra spaces). The report adds up the columns named in TOTAL_COLUMNS.
"""

import argparse
import codecs
import csv
import io
import os
import re
import shutil
import sys
import tempfile
from decimal import MAX_PREC, Decimal, localcontext
from pathlib import Path

# The columns the report adds up. Every input file must have all of them. Set this
# for each order, and change sample/ to match or the sample run will stop.
TOTAL_COLUMNS = ["Quantity"]

# An optional sign, then an optional $, then digits. Commas are accepted only
# between groups of three, so a decimal comma such as 1,50 does not match.
AMOUNT = re.compile(
    r"[+-]?\$?(([1-9][0-9]{0,2}(,[0-9]{3})+|[0-9]+)(\.[0-9]+)?|\.[0-9]+)")
# Amounts such as 1,234 or 1.234: in European notation the comma is the decimal
# mark and the point separates thousands, so these can mean two numbers.
AMBIGUOUS = re.compile(r"[+-]?\$?[1-9][0-9]{0,2}[.,][0-9]{3}")

# Separators looked for when a header does not split: character -> (name, option).
SEPARATORS = {",": ("a comma", '","'), ";": ("a semicolon", '";"'),
              "\t": ("a tab", "tab")}


class InputError(Exception):
    """A problem with the files given, to report without a traceback."""


def parse_amount(value):
    """Return a trimmed value as an exact Decimal, or None if it is empty.

    Raise ValueError for anything else that is not an amount like -$1,234.50.
    """
    if not value:
        return None
    if not AMOUNT.fullmatch(value):
        raise ValueError(f"{value!r} is not an amount")
    return Decimal(value.replace("$", "").replace(",", ""))


def amount_to_add(value, delimiter):
    """Like parse_amount, but explain the problem, and refuse to guess."""
    # A comma-separated file is taken to use the point as its decimal mark.
    if delimiter != "," and AMBIGUOUS.fullmatch(value):
        whole = value.replace(",", "").replace(".", "")
        decimal = value.replace(",", ".") + "0"
        raise ValueError(f"{value!r} can mean two different numbers. Write {whole} "
                         f"if it is a whole number, or {decimal} if it is a decimal")
    try:
        return parse_amount(value)
    except ValueError:
        raise ValueError(f"{value!r} is not a number that can be added up. Write it "
                         "like 1234.50, with a point for decimals") from None


def is_mac_metadata(path):
    """True for the hidden "._name" companion files that macOS creates."""
    if not path.name.startswith("._"):
        return False
    with path.open("rb") as handle:
        return handle.read(4) == b"\x00\x05\x16\x07"


def find_inputs(paths):
    """Return (files, skipped names): folders become their .csv files, in order."""
    found, skipped = [], []
    for path in paths:
        if path.is_dir():
            inside = sorted(item for item in path.iterdir()
                            if item.suffix.lower() == ".csv" and item.is_file())
            metadata = [item for item in inside if is_mac_metadata(item)]
            skipped += [item.name for item in metadata]
            inside = [item for item in inside if item not in metadata]
            if not inside:
                raise InputError(f"no .csv files in {path}")
            found += inside
        else:
            found.append(path)
    return found, skipped


def decode(path, fallback=None):
    """Return (text, encoding name). The fallback is only for files not in UTF-8."""
    data = path.read_bytes()
    advice = ('Open it in your spreadsheet program, save it as "CSV UTF-8", '
              "and run this again. No results were written.")
    # UTF-16 and UTF-32 start with one of these marks, or are full of NUL bytes.
    if data.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE,
                        codecs.BOM_UTF32_BE)) or b"\0" in data:
        raise InputError(f"{path} is UTF-16 text or not a CSV file. {advice}")
    try:
        return data.decode("utf-8-sig"), "UTF-8"
    except UnicodeError:
        pass
    # A UTF-8 mark, or any readable non-English UTF-8 character, means that
    # reading the whole file another way would garble it.
    readable = data.decode("utf-8", errors="ignore")
    if data.startswith(codecs.BOM_UTF8) or not readable.isascii():
        raise InputError(f"{path} mixes UTF-8 with another encoding, or is damaged. "
                         f"{advice}")
    if fallback:
        try:
            return data.decode(fallback), fallback
        except UnicodeError:
            pass
    raise InputError(f"{path} is not saved as UTF-8. {advice}")


def csv_reader(text, delimiter):
    # A space before a quote is skipped, so the quotes still work. Not when the
    # separator is a space: that would merge empty columns.
    return csv.reader(io.StringIO(text, newline=""), delimiter=delimiter,
                      skipinitialspace=delimiter != " ", strict=True)


def header_width(text, delimiter):
    """Number of columns in the first line, or None if its quotes cannot be read."""
    try:
        return len(next(csv_reader(text, delimiter), []))
    except csv.Error:
        return None


def check_separator(path, text, delimiter):
    """Stop if the header splits with another separator but not the one in use."""
    # None: quoted names such as "a";"b" cannot even be read with the wrong one.
    if header_width(text, delimiter) not in (1, None):
        return
    widths = {other: header_width(text, other) or 0
              for other in SEPARATORS if other != delimiter}
    best = max(widths, key=widths.get)
    if widths[best] < 2:
        return
    used = SEPARATORS.get(delimiter, (repr(delimiter),))[0]
    name, option = SEPARATORS[best]
    raise InputError(
        f"{path}: wrong separator? The header line does not split into columns at "
        f"{used}, but it does at {name}. Run again with --delimiter {option}. All "
        "files in one run must use the same separator. If this file really has one "
        "column, put quotes around its name. No results were written.")


def read_csv(path, delimiter=",", fallback=None):
    """Return (rows, encoding): lists of trimmed values, header first."""
    text, encoding = decode(path, fallback)
    check_separator(path, text, delimiter)
    reader = csv_reader(text, delimiter)
    rows, line = [], 1  # line: where the row being read starts
    try:
        for row in reader:
            rows.append([value.strip() for value in row])
            line = reader.line_num + 1
    except csv.Error as exc:
        raise InputError(
            f"{path}: check the quotes on line {line}. A value that starts with a "
            "quote needs a closing quote, with nothing between it and the next "
            f"separator. No results were written. (Detail: {exc})") from None
    if not rows or not any(rows[0]):
        raise InputError(f"{path}: the first line must be a header row")
    return rows, encoding


def merge(paths, delimiter=",", fallback=None):
    """Return (columns, rows, stats). Raise InputError rather than lose data."""
    columns = {}  # matching key -> header as first seen
    records, seen = [], set()
    stats = {"files": [], "blank": 0, "duplicates": 0}
    # matching key -> [name, sum, rows with no value]
    totals = {" ".join(name.split()).casefold(): [name, Decimal(0), 0]
              for name in TOTAL_COLUMNS}
    for path in paths:
        (header, *body), encoding = read_csv(path, delimiter, fallback)
        keys = []
        for name in header:
            name = " ".join(name.split())
            key = name.casefold()
            if key:
                if key in keys:
                    raise InputError(f"{path}: column {name!r} appears twice")
                columns.setdefault(key, name)
            keys.append(key)
        for key, (name, *_) in totals.items():
            if key not in keys:
                raise InputError(
                    f"{path}: there is no column {name!r}, which the report adds up. "
                    "Every file needs it. No results were written.")
        stats["files"].append((path.name, len(body), encoding))
        for number, row in enumerate(body, start=2):
            if not any(row):
                stats["blank"] += 1
                continue
            # A value with no column name above it has nowhere to go.
            if any(row[len(keys):]) or any(v and not k for k, v in zip(keys, row)):
                raise InputError(
                    f"{path}: row {number} has a value in a column without a header")
            record = {key: value for key, value in zip(keys, row) if key and value}
            amounts = {}
            for key, (name, *_) in totals.items():
                try:
                    amounts[key] = amount_to_add(record.get(key, ""), delimiter)
                except ValueError as exc:
                    raise InputError(f"{path}: row {number}, column {name!r}: {exc}. "
                                     "No results were written.") from None
            identity = frozenset(record.items())
            if identity in seen:
                stats["duplicates"] += 1
                continue
            seen.add(identity)
            records.append(record)
            with localcontext() as context:
                context.prec = MAX_PREC  # the default would round long amounts
                for key, amount in amounts.items():
                    if amount is None:
                        totals[key][2] += 1
                    else:
                        totals[key][1] += amount
    # Show each column under the name it has in the files.
    stats["totals"] = [(columns.get(key, name), total, empty)
                       for key, (name, total, empty) in totals.items()]
    rows = [[record.get(key, "") for key in columns] for record in records]
    return list(columns.values()), rows, stats


def build_report(columns, rows, stats):
    lines = ["CSV merge report", "", f"Files read: {len(stats['files'])}"]
    lines += [f"  {name}: {count} data rows, read as {encoding}"
              for name, count, encoding in stats["files"]]
    if stats.get("skipped"):
        lines.append("Skipped (hidden macOS files, not data): "
                     + ", ".join(stats["skipped"]))
    lines += ["",
              f"Rows read: {sum(count for _, count, _ in stats['files'])}",
              f"Blank rows removed: {stats['blank']}",
              f"Duplicate rows removed: {stats['duplicates']}",
              f"Rows written: {len(rows)}",
              "",
              f"Columns: {len(columns)}"]
    for index, name in enumerate(columns):
        empty = sum(1 for row in rows if not row[index])
        lines.append(f"  {name}: {empty} empty values")
    if stats.get("totals"):
        lines += ["", "Totals of the rows written (identical rows count once):"]
        lines += [f"  {name}: {total:f} ({empty} empty values not added)"
                  for name, total, empty in stats["totals"]]
    return "\n".join(lines) + "\n"


def same_file(first, second):
    if first.exists() and second.exists():
        return first.samefile(second)
    return first.resolve() == second.resolve()


def write_results(results):
    """Write all of (path, text, encoding, newline), or leave every path as it was."""
    for path, *_ in results:
        path.parent.mkdir(parents=True, exist_ok=True)
    for path, *_ in results:
        if path.exists() and not (path.is_file() and os.access(path, os.W_OK)):
            raise InputError(f"cannot write {path}: it is a folder, read-only or not "
                             "an ordinary file. No results were written.")
    scratch, staged, moved, keep = [], [], [], set()
    try:
        # Prepare everything, and copies of the old results, before replacing any.
        for path, text, encoding, newline in results:
            target = path.resolve()  # write through a link, do not replace it
            folder = Path(tempfile.mkdtemp(prefix=".merge-", dir=target.parent))
            scratch.append(folder)
            new, old = folder / "new", folder / "old"
            with new.open("w", encoding=encoding, newline=newline) as handle:
                handle.write(text)
            if target.exists():
                shutil.copymode(target, new)
                shutil.copy2(target, old)
            staged.append((path, target, new, old))
        for path, target, new, old in staged:
            os.replace(new, target)
            moved.append((target, old))
    except BaseException as exc:
        for target, old in moved:
            try:
                if old.exists():
                    os.replace(old, target)
                else:
                    target.unlink()
            except OSError:
                keep.add(old.parent)
        if not isinstance(exc, OSError):
            raise
        state = "No results were changed."
        if keep:
            state = ("Some results could not be put back; do not use them. Earlier "
                     "copies are in: " + ", ".join(map(str, keep)))
        raise InputError(f"could not write {path}: {exc.strerror or exc}. Close it if "
                         f"it is open in another program. {state}") from None
    finally:
        for folder in scratch:
            if folder not in keep:
                shutil.rmtree(folder, ignore_errors=True)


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
    parser.add_argument("--encoding",
                        help="encoding of any input file that is not UTF-8, "
                             "e.g. cp1252")
    args = parser.parse_args(argv)

    try:
        # Raises LookupError for a name Python does not know.
        if args.encoding and codecs.lookup(args.encoding).name.startswith(
                ("utf-16", "utf-32")):
            raise InputError("UTF-16 and UTF-32 are not supported; "
                             'save the file as "CSV UTF-8"')
        paths, skipped = find_inputs(args.inputs)
        if same_file(args.output, args.report):
            raise InputError("--output and --report must be different files")
        for target in (args.output, args.report):
            if any(same_file(target, path) for path in paths):
                raise InputError(f"{target} is an input file; choose another place")
        columns, rows, stats = merge(paths, args.delimiter, args.encoding)
        stats["skipped"] = skipped
        merged = io.StringIO(newline="")
        writer = csv.writer(merged, delimiter=args.delimiter)
        writer.writerow(columns)
        writer.writerows(rows)
        # The byte order mark lets Excel recognise UTF-8.
        write_results([
            (args.output, merged.getvalue(), "utf-8-sig", ""),
            (args.report, build_report(columns, rows, stats), "utf-8", None),
        ])
    except (InputError, OSError, LookupError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"Wrote {len(rows)} rows to {args.output}; report in {args.report}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
