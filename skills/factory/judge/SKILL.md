---
name: judge
description: "Check ticket readiness before work starts. Flag gaps, unstated requirements and open decisions on a ticket or parent and its sub-issues."
---

# judge

The readiness gate, run before anything is designed. Run alone or on a line, including parent lines via `open-restaurant` and `assembly-line`. A hard gate: gaps stop the
run; they are never answered on the issue's behalf. Prefix each log line
`restaurant:` under `open-restaurant`, `unattended:` in a headless run,
`judge:` when run alone.

## Input

Provide a card path. Work card format:
`../feature-recipe/references/recipe-card-template.md`. Its `task` names one
ticket. Service card (`../open-restaurant/SKILL.md`): `parent` names a parent issue. Read the issue, its comments and every sub-issue
through the session's tracker tool.

Parent mode when the card is a service card or the issue has sub-issues:
all four rules. One-ticket mode otherwise: only `open-decision` and
`manual-reason`.

With no card, neither `task` nor `parent`, or an issue the tracker cannot read,
stop, write nothing else, and end `not-ready` with `runStatus: blocked`.

## Output

Update the same card:

- `## Decisions` — the verdict line.
- `## Open Questions` — on `not-ready`, one `g<n>` entry per gap.
- `runStatus` — `blocked` on `not-ready`; untouched on `ready`.
- `runQuestion` — `g1` on `not-ready`, only when the card has the field.
- `lastTouched`.

The tracker gets the comment and issue of sections 3 and 4. The verdict is
`ready` or `not-ready`. Keep `phase` and `phasesCompleted` unchanged.

## Settings

Resolve the key and the guidance from the settings folder as
`../../foundations/setup/references/config.md` describes, without opening that file:
`cat .bosi-skills/open-restaurant.md ~/.bosi-skills/open-restaurant.md 2>/dev/null`, current
folder first, then `$HOME`, then the default:

- `open-restaurant.judgeModel` — the model of the judge sub-agent. Default
  `''`: the session's model.

The readiness standard and the readiness lint come from the body of `.bosi-skills/open-restaurant.md`, its `## Guidance` and `## Learnings`,
and from the body of `.bosi-skills/judge.md` once that file exists.

## 1. Lint

Run the readiness lint the guidance names, with the input it asks for. With none
named, skip to the judge and have it check the lint's ground too: in parent
mode every sub-issue has acceptance criteria, one repo, and a blocks graph with
no cycle; in one-ticket mode the ticket has acceptance criteria and one repo. A
lint that fails to run does not pass the gate: log it and treat it as a gap.

## 2. Judge

One sub-agent on `open-restaurant.judgeModel`, with no tools, reads the issue
(and its sub-issues) against the readiness standard the guidance names and
checks only what a lint cannot: `open-decision` (a choice the text leaves
open), `parity-shorthand` (a "same as X" with no criteria of its own),
`missing-contract` (a shape passed between sub-issues that neither states),
`manual-reason` (a manual check with no reason). On one ticket it checks only
`open-decision` and `manual-reason`. It returns
`{ ready, gaps: [{ issue, items: [{ rule, message }] }] }`.

## 3. Not ready

On any gap, create a "Readiness gaps: <id> — <title>" issue that blocks the
parent (in one-ticket mode, the issue) and lists each gap, comment `## Not ready <id>` on the issue with every
gap, write each gap to `## Open Questions` as `g1`, `g2`, …, set
`runStatus: blocked` (and `runQuestion: g1` where the card has the field), log
the verdict to `## Decisions`, and end `not-ready`. A tracker write that fails
is logged; the verdict stays `not-ready`.

## 4. Ready

Comment `## Ready <id>` on the issue, log verdict `ready` to `## Decisions`,
update `lastTouched`, and end `ready`. The line goes on.

## Headless

The driver already loaded `../feature-recipe/references/headless.md`:

- Prefix each log line `unattended:`. Never wait for input.
- Gaps are never answered on the issue's behalf.
- A gap is not a one-way door but a stop.

### Ending a run

On `not-ready`:

1. Make section 3's writes.
2. Set `runStatus: blocked` and `runQuestion` to the first gap's id. Leave
   `runNext`, `phase` and `phasesCompleted` alone.
3. Log the stop to `## Decisions`.

## Stage rules

Follow the prompt's `Stage rules:` without rereading. Otherwise, before step one,
run `cat .bosi-skills/judge.md ~/.bosi-skills/judge.md 2>/dev/null`
and apply `## Guidance` and `## Learnings` per `../../foundations/setup/references/config.md`.
These rules override defaults, not stop conditions. Append them under `Stage rules:`
to every sub-agent prompt.
