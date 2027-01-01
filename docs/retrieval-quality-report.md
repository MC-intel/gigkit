# Retrieval quality report (2026-12-08)

Corpus: .memory/reference/lessons (8 documents, 7 internal, 1 confidential). Ground truth:
docs/retrieval-ground-truth.json (committed before the first query). Raw results: retrieval-validation.json.
Server: course retrieval server, all-MiniLM-L6-v2, paragraph chunking, floor 0.65, keyword fallback.

| Query | Scenario | First result | Method | Result |
|---|---|---|---|---|
| Q1 | direct match | encoding-per-file.md | keyword | FAIL (right document, no score >= 0.65) |
| Q2 | near miss | reject-nul-bytes.md | keyword | PASS |
| Q3 | literal keyword | quoted-paths.md | keyword | PASS |
| Q4 | plain question | no-new-options.md | keyword | FAIL (right document, no score >= 0.65) |
| Q5 | classification boundary | pricing-floor.md absent | keyword | PASS |

**3 of 5: below my threshold of 4 of 5.** Known gap, not fixed; the answer key was not changed.

## Diagnosis
I scored the chunks directly. The expected document is the nearest vector match every time, but
with scores of 0.608 (Q1), 0.635 (Q2), 0.534 (Q3) and 0.446 (Q4). All are under the 0.65 floor,
so every query falls back to keyword search. Semantic chunking was tried the same way and raised
Q1 only to 0.628. For Q5 the confidential document is the best semantic match (0.639), so its
absence is the ceiling working, not a lack of relevance.

## What this means for the agents
Results carry no similarity score, so agents must treat the order as keyword ranking, check the
excerpt before relying on it and cite it.

## Next fix (at the server or corpus, not the key)
Calibrate the floor for this embedding model on a larger query set (about 0.45 would separate
these), or write each lesson with a symptom sentence in the words a developer would use.

## 2026-12-10: floor lowered to 0.45
Four queries (Q6-Q9, docs/retrieval-ground-truth-v2.json) were written and committed before running.
A pass needs the expected document in the top 3 with a vector score at or above the floor (Q5: the
confidential document absent).

| Floor | Pass | Failing |
|---|---|---|
| 0.65 (old) | 3/9 | Q1, Q4, Q6, Q7, Q8, Q9: every query fell back to keyword search |
| 0.45 (new) | 7/9 | Q4 (best score 0.446) and Q9: keyword fallback still returns the right document |

I did not lower it further to catch Q4: that would be tuning to the answer key. The corpus is only
8 documents, so these numbers are weak evidence.

Re-run 2026-12-31 after rewording the root-ignores-chmod lesson: still 7/9 (Q4, Q9 by keyword only).
