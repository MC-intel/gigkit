# Text summary script

Reads a text file and writes a short summary: number of lines, number of words and the most
common words.

## What you need
Python 3.10 or newer, from https://www.python.org/downloads/. Nothing else to install.
Unzip the delivery, then open a terminal in the folder that contains `main.py`.

## Run it on the sample

Windows (PowerShell or Command Prompt):

    py main.py sample\input.txt

Mac (Terminal):

    python3 main.py sample/input.txt

Linux:

    python3 main.py sample/input.txt

The result is written to `output/summary.txt` and replaces any earlier result there.

## Use your own file
Give its path in place of the sample (put quotes around a path that has spaces). The file must
be UTF-8 text.

Options: `-o FILE` chooses where to write the result, `--top 10` lists ten common words, and
`--help` shows all options.

## Check that it works
Windows: `py -m unittest discover -s tests -v`

Mac and Linux: `python3 -m unittest discover -s tests -v`

The last line should say `OK`.
