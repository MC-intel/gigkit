"""Summarize a text file: count its lines and words and list the common words."""

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

# Letters and digits, keeping inner apostrophes ("don't" is one word).
WORD = re.compile(r"\w+(?:['’]\w+)*")


def summarize(text, top=5):
    words = [word.casefold() for word in WORD.findall(text)]
    # Most frequent first; ties in alphabetical order.
    common = sorted(Counter(words).items(), key=lambda item: (-item[1], item[0]))
    lines = [f"Lines: {len(text.splitlines())}",
             f"Words: {len(words)}",
             "Most common words:"]
    lines += [f"  {word}: {count}" for word, count in common[:top]]
    return "\n".join(lines) + "\n"


def positive_int(value):
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("must be 1 or more")
    return number


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="UTF-8 text file to read")
    parser.add_argument("-o", "--output", type=Path,
                        default=Path("output/summary.txt"),
                        help="file to write (default: %(default)s)")
    parser.add_argument("--top", type=positive_int, default=5,
                        help="how many common words to list (default: %(default)s)")
    args = parser.parse_args(argv)

    try:
        text = args.input.read_text(encoding="utf-8-sig")
        if args.output.exists() and args.output.samefile(args.input):
            raise ValueError("the output file must not be the input file")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(summarize(text, args.top), encoding="utf-8")
    except UnicodeDecodeError:
        print(f"error: {args.input} is not UTF-8 text", file=sys.stderr)
        return 1
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"Wrote {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
