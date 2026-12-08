---
project: proj-lessons
classification: internal
doc_type: lesson
---
# Write every result file or none of them

What happened: a bad report path made a run fail after merged.csv had already replaced the earlier good result. Learned: a failed run that leaves new files behind looks like success to a buyer. Apply it: prepare all outputs in temporary files and move them into place only when every one is ready.
