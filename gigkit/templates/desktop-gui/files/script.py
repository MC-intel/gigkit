"""Count the lines, words and characters in a text file.

This is the script the window runs. It is given the chosen file as its only argument,
and whatever it prints is shown in the window.
"""

import argparse
import io
import sys
from pathlib import Path


def report(text):
    # Only CR, LF and CRLF end a line. str.splitlines also splits on form feed and others.
    return (f"Lines: {len(io.StringIO(text, newline=None).readlines())}\n"
            f"Words: {len(text.split())}\n"
            f"Characters: {len(text)}\n")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Count lines, words and characters.")
    parser.add_argument("input", type=Path, help="UTF-8 text file to read")
    args = parser.parse_args(argv)
    try:
        text = args.input.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        print(f"error: {args.input} is not UTF-8 text. "
              "Save the file as UTF-8, then run it again.", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    # UTF-16 without a byte order mark can decode as UTF-8, leaving NUL characters.
    if "\0" in text:
        print(f"error: {args.input} is not UTF-8 text. "
              "Save the file as UTF-8, then run it again.", file=sys.stderr)
        return 1
    print(report(text), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
