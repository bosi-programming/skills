# Early unblock

Section 5 of `../SKILL.md`.

Early unblock needs the service card's `## Contract`. With no `## Contract`
there is no early unblock: a dependent in another repo waits until the
blocker's card is finished. A sub-issue line without `plan-code` writes no
unblock note, which has the same effect.

When B is blocked by A in another repo, B needs A's shapes, not A's code, so
it starts long before A's PR.

1. **The ask.** When A's `plan-code` stage starts, tell it who A blocks and
   what each needs, read from the parent's `## Contract` (A the producer, B a
   consumer). Besides `## Interfaces`, it writes, for each such B,
   `{scratch}/unblock/<A>-to-<B>.md` holding: the shapes B consumes, copied
   from A's `## Interfaces` and checked against the contract; each difference
   from the contract on its own line; and what B still cannot rely on, such as
   an endpoint not deployed until A's PR merges.
2. **Earliest point.** The end of A's `plan-code` stage is the earliest point,
   since A's names, signatures and files are fixed there. When the stage cannot
   give B what it needs — A's plan too vague, or a thing that only exists once
   A's code runs, such as a generated client — the note says so and names the
   later point at which A can: the end of A's `code` stage, or A's pushed
   branch. Ask again at that point, through the same file.
3. **Follow-up.** When a note leaves B a gap, ask the agent that wrote it a
   follow-up question, by continuing that sub-agent where the runtime allows it
   (in Claude Code, `SendMessage`), else by a new sub-agent that reads A's
   card. Never guess on B's behalf.
4. **The handoff.** Copy the note into B's card as
   `## Upstream interfaces (<A>)` before B's `plan-code` starts, log
   `restaurant: started <B> early on <A>'s interfaces` to B's `## Decisions`,
   and start B at once, beside A's writers. B's `plan-code` stage and both
   writers code to that section as fixed input; B's tests stub A's side at that
   shape and never call A's unfinished code. Record the note in the service
   card's `## Unblock notes`.
5. **A change.** A's agents never change a shape they handed off without
   saying so: the change goes into the unblock file as a new dated entry and
   into A's `## Decisions`. Read the file each time one of A's stages returns.
   On a change, update B's `## Upstream interfaces (<A>)` and tell B's current
   or next stage to adapt; if B already opened its PR, send B back to its
   `code` stage.
6. **Chains.** In a chain where A blocks B and B blocks C, C waits for B's
   note, which B writes at the end of its own `plan-code` stage, already built
   on A's note. Each hop happens at the earliest point, never at PR time.
