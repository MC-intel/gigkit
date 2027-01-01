# Sanitization note

- Data used: this repository's own template code, sample files with invented data, and defect
  descriptions. No customer, buyer or employer data.
- The "pricing floor" lesson is invented for the classification exercise and says so.
- Package prices are placeholders, not published listings.
- Home folder paths in two working notes were replaced with `~/` and a stray generated summary
  was removed on 2026-12-31. The files are still in git history.
- A secret-scan hook runs before commits; no keys or tokens are stored. The model login lives in a
  Docker volume outside the repository.
- One phrase in a saved holdout record (H5.json, holdout-2) was changed because the hook read it as
  a credential; the change is noted next to it.
- Logs published here contain role names, operation names, document file names and times.
- AI assistance: the implementation, measurements and these documents were produced with Claude
  Code on my machine under my instructions.

## Pass 2 (2027-01-01)
Study transcripts in .eval-artifacts/runs/study-* were scanned for home paths, email addresses,
tokens and private network addresses; the hits are an invented `/home/u/a.txt` in model output and
the scanner reading a reviewer sentence about `is_file()` as a password (study-B2/H5.json, marked allowed).
The model login is no longer placed in the agent container (ADR-010).
