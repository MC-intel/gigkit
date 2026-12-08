---
project: proj-lessons
classification: internal
doc_type: lesson
---
# A NUL byte means the file is not plain UTF-8 text

What happened: UTF-16 files without a byte order mark were decoded without any error and produced wrong word and character counts or NUL-filled output with exit status 0. Learned: a successful decode does not prove the text was decoded correctly. Apply it: stop when the raw bytes contain a NUL byte, write no results, and tell the user to save the file as UTF-8.
