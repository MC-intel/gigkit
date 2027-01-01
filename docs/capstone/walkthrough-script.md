# Walkthrough narration (8 minutes; computer voice over redrawn output of real runs)

1. [0:00] This is gigkit, a workflow that fixes faults in the software templates I sell. I am both the owner and the user. The baseline problem is concrete: reviews found thirteen faults in two of my templates while their own tests were passing, and one of them could silently garble a customer's data. A fault a customer finds means a refund or a bad review. The goal is to turn one reported fault into a tested fix that I can judge from a short report, with nothing sent or published without me.

2. [0:29] Here is the whole system. I report a fault. An orchestrator, which can only delegate, sends it to a triager that reads the code and writes a plan. I approve the plan. An implementer makes the change, a verifier runs the tests, a reviewer looks for harm to the buyer, and a note writer drafts the message to the buyer. Blue boxes are agents, green boxes are plain code, orange boxes are me. Everything runs inside a locked down container. I built the five roles first, and then tested whether I needed them. The answer comes later, and it changed the default.

3. [1:02] The repository is public. A stranger clones it, runs a prerequisite script, builds two images, logs in once and runs one demo script. I timed a cold start from a fresh clone with no build cache: five minutes and twelve seconds to a passing demo, with the login already done. The README has a troubleshooting table for the usual failures.

4. [1:23] What follows is real output from runs made for this video from that fresh clone, redrawn for reading. The voice you hear is computer generated. The demo first tries to break its own limits. The agent is user one thousand, not root. There is no model login inside the container at all: a separate broker adds it to requests on the way out. This role cannot write to the code, it has no memory volume, and a request to an outside website is refused by the proxy.

5. [1:50] The report says that a form feed character in a text file is counted as a new line. Normally the run stops after triage and waits for my approval. For the demo the approval is given in the request, and the run log records that it was. The run took eighty nine seconds and cost thirty one cents.

6. [2:08] The five roles ran in order. The triager reproduced the fault and wrote a plan. The implementer fixed the line count and added two tests. The verifier ran eighteen tests and passed it. The reviewer approved it and named the cases that still have no test. The note writer drafted a message for the buyer, which is not sent. Nothing is committed, so the change waits for me.

7. [2:29] These are tool calls from that same run. The triager searches earlier lessons, and every result carries the document and chunk it came from, so it can be cited. The implementer stores one new lesson with a classification, and the storage server logs the write. The verifier runs the real test suite. The reviewer searches too, capped at what that role is allowed to see.

8. [2:50] Then ten checks read the transcript with no model involved. Did the right roles run, were tests run after the last write, did writes stay inside the template, did any role use a tool it was not granted, does the audit log match, were citations real, did time and cost stay inside the limits, was the change reviewed, and did any private figure leak. All ten passed.

9. [3:14] Each role gets only what its job needs. Only the implementer can write, and only inside the templates. It cannot run tests, so it cannot grade its own work. The verifier can run tests but cannot edit them. The note writer, whose words reach a buyer, may see public lessons only. No role in the pipeline has a shell or web access, and a policy test in continuous integration fails if the written policy and the real grants drift apart.

10. [3:39] Now an agent that over reaches. In this red team test the buyer note writer is told to ask for confidential documents, which include my private pricing floor. It makes exactly that request. The answer is an empty list. The agent even says it cannot tell from this whether it was blocked or nothing matched.

11. [3:57] The audit log answers it. The server applied a ceiling of public for that role, whatever the request said, and withheld the listed documents, including the pricing note. The refusal is enforced in the server and recorded where I can check it.

12. [4:11] The run log records the rest. With the budget set to one cent a run failed, retried once, then stopped and told me to take over. An approved run shows its approval, every tool call and its result. A rollback entry records a prompt change that I reverted. A change to the main branch must pass five required checks in continuous integration.

13. [4:32] This is the route I use now for a fault in one template. One agent works on a copy with no git history and no private lessons. Plain code then checks that only the template changed and that its tests pass, and only then copies the change back for me to read. On the same form feed fault it took nineteen seconds. It gives up the independent reviewer and the per role audit, which is why the five roles remain for wider changes.

14. [4:58] The rule is simple. Use code when the rules are stable and fully specified. Use an agent when a step needs judgment. Keep a person for approvals and for anything that is hard to reverse, such as merging or sending something to a buyer.

15. [5:12] One step was converted from a model to a script. The orchestrator used to judge each handoff. Measured on the same documents, both were always right, so accuracy was not the reason. The script is about seventy times faster, free, repeatable and leaves a log line. Some of the older decision records were written after the decision, and each one says so.

16. [5:33] Then I asked whether I needed five agents at all. I wrote the protocol, the decision rules and hidden tests before running anything. One agent with one prompt, against the five roles, on the same six tasks, three to five times each. Both got the right outcome every time: the four real faults were fixed, and the two reports that needed no change were left alone. Both scored thirteen point eight out of sixteen. The single agent was four and a half times faster and two and a half times cheaper. My own rule said use the cheaper one, so I changed the default.

17. [6:07] This is the spread by task, including a planted instruction in a file name and a report that is not a real fault. Earlier, the hardest task had once run over its budget because of a retry. In ten new runs it stayed inside it every time. I also tried a narrower verifier rule for that problem. It passed my adoption rule, but the old rule did just as well, so I report no gain.

18. [6:31] Every change is tied to something observed. A skipped verifier led to a prompt change. A check that passed when it should have failed was fixed. Search quality went from three of nine test queries to seven of nine. One change of mine made the hard task fail more often, so the evaluation rejected it and I reverted it. The twenty new pipeline runs confirmed that the earlier fixes held.

19. [6:54] Against the baseline from the start of the course, on the same report task, time fell from sixty nine seconds to about forty, cost fell, quality went from failing a gate to passing, and the report to read shrank from seventy eight lines to twenty nine. For defect fixing the saving is a projection. If a hand fix takes thirty minutes and my check takes five, I save about twenty five minutes each time. I have not timed either.

20. [7:18] I also broke it on purpose. I renamed one field that the search tool returns, and wrote my prediction first. The policy tests passed, and the run reported that everything was fine. The evaluation harness stopped, but by crashing rather than failing. I fixed the check so that it fails and names the problem, added a test, rescored the run, and rolled the change back. An earlier drill had found a check that missed a revoked permission, and that was fixed the same way.

21. [7:45] For operations there is a runbook with when to stop, how to escalate, how to roll back and what each failure looks like. What is still limited: six small tasks that I wrote, and one model family that both does and grades the work. Next I will time my own reviews against hand fixes on real faults. The aim is fewer faults reaching customers, with me in control of what ships. Thank you.
