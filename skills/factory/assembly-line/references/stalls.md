# Stalls

A driver that runs stages through sub-agents or background shells applies this
while its run goes on. `<prefix>` is the driver's log prefix, such as `line:`,
and a step is whatever the driver restarts: a stage or a unit.

- A sub-agent or background shell whose output has not grown for 30 minutes is
  stalled, such as a shell stuck on a command that never returns.
- Stop it: `TaskStop` on its id in Claude Code, the runtime's own stop
  elsewhere.
- Log `<prefix>: stalled <id> <last command>` to `## Decisions`.
- Start its step again once.
- A second stall on the same step stops the run with `runStatus: blocked`, and
  the driver's close-down runs.
