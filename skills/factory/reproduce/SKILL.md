---
name: reproduce
description: "Reproduce a reported bug on the default branch before implementation, without editing tracked files. Block the ticket if not reproduced."
---

# reproduce

The bug reproduction step, run before a bug's design. Run alone or on a line, including sub-issue lines via `open-restaurant` and `assembly-line`. Prefix each
log line `restaurant:` under `open-restaurant`, `unattended:` in a headless run,
`reproduce:` when run alone.

## Input

Provide a card path. Work card format:
`../feature-recipe/references/recipe-card-template.md`. Its `task` names the
bug ticket. Under `open-restaurant` it is the sub-issue's own card, which
`../open-restaurant/SKILL.md` opens, run in its repo's checkout. Read the ticket
and its comments through the session's tracker tool.

The stage does not judge whether the ticket is a bug: the line, or
`open-restaurant`'s bug marker, decides.

With no card, no `task`, a ticket the tracker cannot read, or a folder that is
not a git checkout, stop, write nothing else, set `runStatus: blocked` and log
it. There is no verdict.

## Output

Update the same card:

- `## Reproduction` — what it tried and what it saw; on `not-reproduced`, the
  first line is `Comment: <link>`; made when missing.
- `## Decisions` — the verdict line.
- `## Open Questions` — on `not-reproduced`, entry `r1`.
- `runStatus` — `blocked` on `not-reproduced` and bad input; untouched on
  `reproduced`.
- `runQuestion` — `r1` on `not-reproduced`, only where the card has the field.
- `lastTouched`.

On `not-reproduced` the stage also posts the `## Blocked <id>` comment on the
ticket. The verdict is `reproduced` or `not-reproduced`. Keep `phase` and `phasesCompleted` unchanged.

## 1. Try

One sub-agent tries to reproduce the bug on `origin/<default branch>`, after
`git fetch`, following the ticket's steps. It may run commands and tests. It
edits no tracked file, commits nothing and pushes nothing, so uncommitted work
in the checkout stays. It returns what it tried, each command or step, and what
it saw.

## 2. Not reproduced

If the bug did not happen, comment `## Blocked <id>` on the ticket, `<id>` the
ticket identifier, with what it tried and what it saw. Write `## Reproduction`:
first line `Comment: <link>` with the comment's link, then what it tried. Write
`r1` to `## Open Questions`
(`- r1 — reproduce: <id> did not reproduce on origin/<default branch> — options: add steps to the ticket | close the ticket — recommendation: add steps to the ticket — answer:`),
set `runStatus: blocked` and `runQuestion` to `r1` where the card has the field,
log verdict `not-reproduced` to `## Decisions`, update `lastTouched`, and end
`not-reproduced`. A tracker write that fails is logged and the stage stops with
`runStatus: blocked`.

## 3. Reproduced

If the bug happened, write what it tried and saw to `## Reproduction`, log
verdict `reproduced` to `## Decisions`, update `lastTouched`, and end
`reproduced`. Post no comment. The line goes on.

## Headless

The driver already loaded `../feature-recipe/references/headless.md`:

- Prefix each log line `unattended:`. Never wait for input.
- A bug that does not reproduce is never fixed or guessed at on the ticket's
  behalf.
- `not-reproduced` is a stop with `runStatus: blocked`, not a one-way door.

### Ending a run

On `not-reproduced`:

1. Make section 2's writes.
2. Set `runStatus: blocked` and `runQuestion` to `r1`, where the card has the
   field. Leave `runNext`, `phase` and `phasesCompleted` alone.
3. Log the stop to `## Decisions`.

## Stage rules

Follow the prompt's `Stage rules:` without rereading. Otherwise, before step one,
run `cat .bosi-skills/reproduce.md ~/.bosi-skills/reproduce.md 2>/dev/null`
and apply `## Guidance` and `## Learnings` per `../../foundations/setup/references/config.md`.
These rules override defaults, not stop conditions. Append them under `Stage rules:`
to every sub-agent prompt.
