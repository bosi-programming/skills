# Several tickets

How `../SKILL.md` runs more than one ticket id as a queue.

With more than one ticket id, the run is a queue:

1. **Lines first.** Read and validate every ticket's line, as section 1 says, before the first ticket starts. A ticket with no line, or a line the validator rejects, is left out of the queue; the chat names it and the error, and the rest go on.
2. **One at a time.** Each ticket gets its own card and its own run, sections 1 to 7, close-down included, before the next ticket starts. Log `line: queue <i>/<n> <ticket>` to its card's `## Decisions` when it starts.
3. **Go on after a stop.** When a ticket ends at `runStatus: gate`, `blocked` or `needs-input`, the queue moves to the next ticket. A ticket blocked by an earlier ticket in the queue that did not reach `runStatus: terminal` is skipped: log `line: queue skipped <ticket> blocked by <ticket>` to the chat report, and start no card for it.
4. **Same mode.** The auto gates mode from the input holds for every ticket in the queue.
5. **Report.** At the end, give one report: each ticket, its end state, its PR link or its open question, and its **Next for the factory**.
