# gigkit
Turn a freelance order into a tested, checked, packaged delivery.

Why: gigs are listed on Fiverr, Upwork and Contra, but nothing covers the step after an order
arrives. gigkit scaffolds the work, checks it for leaks and failures, and builds the zip the buyer
gets. It never sends anything: the owner approves and sends.

## Usage
Run from the repo root with `python3 -m gigkit`, or from anywhere with `bin/gigkit`.

    bin/gigkit templates                 # id and title of each template
    bin/gigkit new blank my-first-order  # create a workspace, print its path
    bin/gigkit list                      # name, template, status, created (tab separated)

Workspaces live in `$GIGKIT_HOME` (default `~/Documents/gigs`):

    my-first-order/
      order.json   # template, name, created (UTC), status (starts as "new")
      work/        # what you build for the buyer
      samples/     # reference material, such as the buyer's input files

Names are 1-64 characters from letters, digits, `.`, `_` and `-`, starting with a letter or
digit. `new` never overwrites anything that already exists. Errors exit non-zero.

## Templates
- `blank`: empty workspace.
- `python-script`: command line script (`main.py`, argparse) that summarizes a text file.
- `csv-automation`: `merge_csv.py` merges and cleans CSV files and writes a summary report.

`python-script` and `csv-automation` are runnable as generated: each puts the script, synthetic
sample input, unittest tests and a buyer-facing `README.md` (Windows, Mac and Linux) in `work/`.
Adapt them to the order, including that README. Run their tests from inside `work/`:

    python3 -m unittest discover -s tests -v

## Adding a template
Create `gigkit/templates/<id>/template.json` (the id follows the same rules as names):

    {"title": "Blank workspace", "test": ["python3", "-m", "unittest", "discover", "-s", "tests", "-v"]}

`test` is the test command as a list of arguments. Anything in `gigkit/templates/<id>/files/`
is copied into a new workspace's `work/`.

## Rules for contributors
- Python 3.12, standard library only. Tests: `python3 -m unittest discover -s tests -v`.
- No network calls. No real personal data, buyer names or account details in the repo.
