# Rules for gigkit templates (shipped to buyers)

Owner: repository owner. Agents read this file and never edit it.

1. Never finish successfully with wrong output. If input cannot be handled correctly, stop,
   write no result files, and say in plain words what the buyer should do.
2. Buyers are not programmers: do not add command line options to fix a defect.
3. Standard library only. Python 3.10 or newer.
4. A package in gigkit/packages.json must not promise something the template does not do.
5. Nothing is ever sent to a buyer or a marketplace by a program or an agent.
6. No real buyer data in samples or tests.
