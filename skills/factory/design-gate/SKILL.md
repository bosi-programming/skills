---
name: design-gate
description: "Get approval for a ticket’s proposed schema change, migration or public contract before implementation. Use after plan-code."
---

# design-gate

The gate between a risky plan and its code. When `plan-code` writes a plan that
changes a database schema, a migration or a public contract, it raises
`schema-change` in `## Signals`, and `assembly-line` adds this stage right
after `plan-code`. The stage posts the plan on the ticket and stops for a
person to approve it or ask for changes. It never sits on a saved line.

It runs as a stage under `assembly-line`, and also runs alone. Append any project rules from the driver verbatim under `Project rules:`. Prefix each log line `relay:` under `recipe-relay`,
`line:` under `assembly-line`, `unattended:` in a headless run, and
`design-gate:` when run alone.

## Input

Path to a work card matching `../feature-recipe/references/recipe-card-template.md`.
Its `task` names the ticket; its `## Solution`, `## Implementation Plan` and
`## Interfaces` hold the plan `plan-code` wrote.

## Output

Update the same card:

- `## Decisions` — the `Plan comment:` line, then one line for the verdict.
- `## Open Questions` — the gate question while the stage waits.
- `runStatus` — `gate` while the stage waits for a person, `running` once
  the person answers.
- `lastTouched`.

The verdict is `approved` or `changes`. The stage leaves `phase` and
`phasesCompleted` alone, opens no ticket and commits no code.

## 1. Read the plan

Read the card's `## Solution`, `## Implementation Plan` and `## Interfaces`,
and the `schema-change` lines in `## Signals`, which name the plan lines that
brought the stage onto the line.

With no card, no `task`, a ticket the tracker cannot read, or a card missing
`## Solution`, `## Implementation Plan` or `## Interfaces`, stop: nothing posted.
Write an entry to `## Open Questions` naming what is missing, set
`runStatus: blocked` and log it. There is no verdict.

## 2. Post the plan

Post the plan as one new comment on the ticket the card's `task` names, through
the session's tracker tool. It opens with a `## Plan for review` heading and the
attribution line, then the `schema-change` evidence lines, then the card's
`## Solution`, `## Implementation Plan` and `## Interfaces` as they stand.

A rerun after `changes` posts a new comment: never edit an old one, so the
thread keeps each round of the plan.

Write `Plan comment: <link>` to `## Decisions`. With no tracker tool in the
session, post nothing: the plan stays on the card, the line reads
`Plan comment: not posted — no tracker tool`, and the gate question says the
plan was not posted.

## 3. Gate

The comment of section 2 is posted before the gate, so a person can read it
while the line waits. Set `runStatus: gate`. Write the question to
`## Open Questions` ("approve the plan of <ticket>, or say what to change").
The question ends with the plan comment link: the link section 2 posted this
round and wrote to the `Plan comment:` line, never one from an earlier round.
With no tracker tool, it ends with `not posted — no tracker tool` instead. The
question is never a placeholder such as `{link}` or `<link>`. Post the question
in chat and stop. The stage is `gate: human`: `assembly-line` resumes
it with the person's answer. On either answer, set `runStatus: running`
before ending, so the card no longer reads as stopped at the gate.

- Approval: log `<prefix> design-gate approved` to `## Decisions`, update
  `lastTouched` and end `approved`. The line continues with the step after this
  one.
- A request for changes: log `<prefix> design-gate changes — <what to change>`
  to `## Decisions`, in the person's words, so the next `plan-code` reads them.
  Update `lastTouched` and end `changes`. The line goes back to the latest
  `plan-code` at most twice, then to a person. The rerun of `plan-code` raises
  `schema-change` again, and this stage posts a new comment.

## Auto gates

Enable only with the exact prompt line `Auto gates: on`. With no
such line it is off, and section 3 stops at the gate.

When on, section 3 takes its recommendation instead of stopping: approve.
Section 2 still posts the plan first. Log `<prefix> auto-gate: design-gate gate
took approved` to `## Decisions` (an `auto-gate:` line), set `runStatus: running`, update `lastTouched`
and end `approved`; the line continues with the step after this one. A bad
input and `needs-input` still stop the stage. A `changes` verdict past the
return limit has no safe recommendation: its recommendation is `stop`, so write
`needs-input`, and log `<prefix> auto-gate: design-gate past limit took stop`.

## Headless

The driver already loaded `../feature-recipe/references/headless.md`:

- Prefix each log line `unattended:`.
- A bad input stops with `runStatus: blocked`; a question with no reasonable
  default sets `runStatus: needs-input`.
- Section 3 is the stop: the run waits for a person, since approving a plan
  that changes a schema, a migration or a public contract is not a decision
  the run takes for them, except under _Auto gates_ above.

### Ending a run

At the gate, and on a bad input:

1. Write the entry to `## Open Questions`.
2. Set `runStatus: gate` at the gate, `blocked` on a bad input, or
   `needs-input` on a question with no default, and `runQuestion` to the
   entry's id where the card has the field. Leave `runNext`, `phase` and
   `phasesCompleted` alone.
3. Log the stop to `## Decisions`.

## Stage rules

Follow the prompt's `Stage rules:` without rereading. Otherwise, before step one,
run `cat .bosi-skills/design-gate.md ~/.bosi-skills/design-gate.md 2>/dev/null`
and apply `## Guidance` and `## Learnings` per `../../foundations/setup/references/config.md`.
These rules override defaults, not stop conditions. Append them under `Stage rules:`
to every sub-agent prompt.
