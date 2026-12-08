---
project: proj-lessons
classification: internal
doc_type: lesson
---
# Decide the text encoding of each input file separately

What happened: the csv-automation template applied one --encoding cp1252 option to every file, so a UTF-8 file merged next to a cp1252 file was garbled and the program still exited successfully. Learned: one encoding setting for a whole batch silently corrupts mixed input. Apply it: read each file on its own, try UTF-8 first, use a fallback only for files that are not UTF-8, and report how every file was read.
