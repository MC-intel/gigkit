# Fixing product bugs with supervised AI helpers

**The problem.** I sell small software jobs. The starting templates go to paying customers, and
reviews found 13 faults in two of them although their own tests passed. One could silently garble
a customer's data. A fault a customer finds means a refund or a bad review.

**What I built.** I describe a fault in plain words. One AI helper checks it is real and plans the
fix. I approve the plan. A second makes the fix, a third tests it and cannot edit it, a fourth
looks for harm to the customer, and a fifth drafts the note to the customer. I read the change
before it goes in. Nothing is sent or published without me.

**Cost.** About 1.5 to 2 minutes and 25 to 35 cents per fix (measured). A hard case took over 4
minutes and 70 cents, over the limit I set.

**Time and money saved (a guess until I time it).** If a hand fix takes 30 minutes, and the helpers
take under 2 and my check 5, that is about 23 minutes per fault, about 1.6 hours a month at four
faults. At an example rate of $30 an hour that is about $47 a month, against about $1.25 in model
cost.

![Minutes per fault](one-pager.png)

**Defects.** Two template faults have been fixed with the workflow so far. There is no customer
refund or complaint figure yet, so I claim no money recovered.

**Quality.** On six test faults kept aside, five passed every check. The sixth is too slow and
costly. The extra helpers did not raise the scores; they add a second look and a customer note.

**Protections that were tested.**
- The helper that writes customer text cannot read my private pricing notes, and the attempt is
  recorded.
- The helpers work in a sealed box that can only talk to the AI provider and cannot read the
  stored login.
- A spending limit stops a runaway job.
- The main code refuses changes when a required check fails or does not run.

**Risks that remain.** Few repeated runs, so the numbers can move. The same kind of AI does and
grades the work. A passing test can still miss the real problem, so I read every change.

**Decision and next step.** Keep using it for template faults. Over the next ten faults, time my
own checking and hand fixes. If checking is not clearly faster than fixing, drop the extra helpers.
