# gigkit
Turn a freelance order into a tested, checked, packaged delivery.

Why: gigs are listed on Fiverr, Upwork and Contra, but nothing covers the step after an order
arrives. gigkit scaffolds the work, checks it for leaks and failures, and builds the zip the buyer
gets. It never sends anything: the owner approves and sends.

## Rules for contributors
- Python 3.12, standard library only. Tests: `python3 -m unittest discover -s tests -v`.
- No network calls. No real personal data, buyer names or account details in the repo.
