# Fixing product bugs with supervised AI helpers

**The problem.** I sell small software jobs. The starting templates go to paying customers, and
reviews found 13 faults in two of them although their own tests passed. One could silently garble
a customer's data. A fault a customer finds means a refund or a bad review.

**What I built.** I describe a fault in plain words. An AI helper in a sealed box fixes it and
proves it with a test; plain code checks it touched nothing else; I read the change before it goes
in. For bigger changes, five helpers split the work and I approve the plan first. Nothing is sent or
published without me.

**Cost.** About 20 seconds and 9 cents per fix (measured over 18 test runs, all with the right outcome).

**Time and money saved (a guess until I time it).** If a hand fix takes 30 minutes and my check
takes 5, that is about 25 minutes per fault, about 1.6 hours a month at four faults. At an example
rate of $30 an hour that is about $49 a month, against about $0.36 in model cost.

![Minutes per fault](one-pager.png)

**Defects.** Two template faults have been fixed with the workflow so far. There is no customer
refund or complaint figure yet, so I claim no money recovered.

**Quality.** On six test reports kept aside (four real faults, two that needed no change), every run
got the right outcome (38 of 38). I tested five
helpers against one: same quality, and one was 4.5 times faster and 2.5 times cheaper, so one is now
the default.

**Protections that were tested.**
- The helper that writes customer text cannot read my private pricing notes, and the attempt is
  recorded.
- The helpers work in a sealed box that can only talk to the AI provider and cannot read the
  login: it is not in the box at all.
- A spending limit stops a runaway job.
- The main code refuses changes when a required check fails or does not run.

**Risks that remain.** The test faults are small and written by me. The same kind of AI does and
grades the work. A passing test can still miss the real problem, so I read every change.

**Decision and next step.** Use the single helper for template faults. Over the next ten, time my
own checking and hand fixes. If checking is not clearly faster than fixing, stop using it.
