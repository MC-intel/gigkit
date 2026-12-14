# gigkit: fixing product bugs with supervised AI helpers

**The problem.** I sell small software jobs. The starting templates go to paying customers, and some
had faults that their own tests did not catch, including one that could silently garble data.

**What I built.** I report a fault in plain words. One AI helper checks it is real and plans the fix,
a second makes it, a third tests it and is not allowed to edit. I approve the plan and the result.
Nothing is published or sent without me.

**What it costs and takes.** About 70 seconds and 20 to 25 cents per fault (measured). If a hand fix
takes half an hour, that is roughly 25 minutes saved each time (an estimate, not a measurement).

**What it prevented or caught.**
- A helper that writes customer text cannot read my private pricing notes: the request returns
  nothing and is recorded.
- The helpers work in a sealed box that can only talk to the AI provider.
- If someone weakens the automatic checks, a separate check fails and says which one.
- A cost limit stops a runaway run.

**Risks that remain.** Merging into main is blocked by GitHub when a required check fails or does not run (tested on two
throwaway pull requests). The setting itself is not watched by any check. Results rest on a small number of runs. A passing test can still miss the real problem, so I
read each change.

**Next.** Pay for or publish the repository so checks are enforced, repeat each measurement several
times, and try the cheaper model on more faults.
