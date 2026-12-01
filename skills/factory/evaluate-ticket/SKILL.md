---
name: evaluate-ticket
description: Evaluate a ticket before anything gets designed — load the task, decide whether to grill it with grill-me, and write the work card's Problem and Goal & measure sections. The first build stage. Runs alone on a work card, or with no card finds or makes one. Use when someone wants a ticket evaluated, its problem and acceptance criteria settled before design, or this stage redone on a card.
---

# evaluate-ticket

Understand the task and the code it lands on before anything gets designed.

`feature-recipe` and `recipe-relay` run this stage through this skill, and it
also runs alone.

## Input

The path to a work card, the markdown file that carries a task from one stage
to the next. Its shape is `../feature-recipe/references/recipe-card-template.md`.

With no card, load, read completely and execute
`../feature-recipe/phases/phase-0-start.md`. It finds the card for the task or
makes one, then routes back here.

## Output

The same work card, with this stage's parts written:

- `## Problem` — problem statement, acceptance criteria, edge cases,
  dependencies.
- `## Goal & measure` — what changes for whom, where we see it, after release;
  or one `No product metric:` line.
- `## Decisions` — the grill-or-skip call and what was settled.
- `## Open Questions` — any gap nothing could settle.
- Frontmatter — `phase` set to `evaluate-ticket`, `evaluate-ticket` appended
  to `phasesCompleted`, `lastTouched` updated.

## 1. Load the task

Read whatever the work card's `task` field points at. If it names something
a tool already in this session can fetch (an issue tracker link, a document),
fetch it and present the real title, description, and any acceptance
criteria already stated. Otherwise take the user's description as given.

## 2. Decide whether to grill, then close the gaps with `grill-me`

Make the grill-or-skip call first, against the task as loaded in section 1
and the code it lands on. Facts you can look up are your job and
never count as open.

- **Complex** — any of: it touches more than one module or system; it adds
  or changes a contract (exported API, route, schema, migration, config
  key, event); it has more than one reasonable design; it includes a
  one-way door; it depends on another team.
- **Undefined** — a completeness dimension (the problem, who benefits,
  how we will know it worked, scope, testable acceptance criteria, edge
  cases, dependencies) that the task does not state and the code cannot
  settle.

Grill when the work is Complex or Undefined. Skip only when it is simple
and every dimension is answered. Unsure means grill.

On a skip, state the call and its reason in one line and move on to
section 3 — no confirmation question, since asking would itself be a round
of questions. Write `## Problem` from the task alone and log
`grill-me skipped: <reason>` to `## Decisions`. If the user says "grill it",
take the grill path below.

On a grill, check what the loaded task already states before seeding
anything — a ticket that already gives a stated benefit, scope, or
acceptance criteria has answered that dimension; don't reopen it from
scratch. Seed the design tree with only the dimensions still open, drawn
from the standard completeness set for a task like this one: the problem
it solves, who benefits and how, how we will know it worked, what's in and
out of scope, testable
acceptance criteria, edge cases and error scenarios, and any external
dependencies. Invoke the
`grill-me` secondary skill that is on `./dependencies/grill-me.md` against
that tree until its frontier is empty — this replaces asking one or two
clarifying questions at a time; the round-based frontier questioning gets to
the same place faster and more completely.

## 3. Write the Problem section

Once section 2 is done, write the `## Problem` section of the work card:
the problem statement, the acceptance criteria, edge cases, and
dependencies — whichever the task already stated outright, plus whatever the
grilling settled for the rest, if it ran. Nothing that answered a dimension
gets dropped just because it didn't come from a question.

Then write `## Goal & measure`, so every later stage and every agent knows
what done means beyond the tests:

- **What changes for whom** — the outcome, and the user, customer or team it
  reaches.
- **Where we see it** — the dashboard, query, metric or report that shows the
  change, named as the source names it.
- **After release** — the signal to watch and the direction or target that
  counts as success.

When the change has no product signal (a refactor, a chore, internal
tooling), write one `No product metric:` line instead, with the indirect
benefit and how to check it. Never invent a dashboard, a metric or a target:
a bullet nothing supports stays out, and the gap goes to
`## Open Questions`.

If the task came from a tracker with validated, agreed content, record that
validated version back there too — as an outcome ("update the ticket with
what we settled on"), not by naming a specific tool; use whatever's already
available in this session for that tracker.

Append one line to `## Decisions`: what was settled and why. Update the
frontmatter — `phase: 'evaluate-ticket'`, append `evaluate-ticket` to
`phasesCompleted`, `lastTouched`.

## 4. Stage done

> **Stage done. [C] Continue here (recommended) — straight into `plan-code`; both stages are still pre-code. [N] New session — resume the next stage fresh.**

**N:** confirm the card is saved, tell the user to resume with the same
trigger phrase in a new session — Phase 0 will pick up here. End the session.

**C:** load, read completely, and execute
`../plan-code/SKILL.md`.

## Headless

Read `../feature-recipe/references/headless.md`. In a headless run:

- Set `runNext: evaluate-ticket` as you start, so a run that dies here can be
  picked up from the card.
- Section 2's grill-or-skip call is the same: Complex or Undefined means
  grill, unsure means grill. A skip logs
  `unattended: grill-me skipped — <reason>` to `## Decisions`.
- When the call is to grill, the grilling still builds the design tree, but
  takes the recommended answer at each frontier question instead of asking
  and waiting — there's nobody to answer. Log the settled tree to
  `## Decisions` prefixed `unattended:`, one line per dimension rather than
  one per question.
- Sections 1 and 3 are unchanged: load the task,
  write `## Problem` and `## Goal & measure` from the task and the tree's
  settled answers, record back to the tracker if one is available.
- A Goal & measure bullet no source supports is not a reason to stop: leave
  it out and log `unattended: goal & measure gap — <what is missing>` to
  `## Decisions`, so the reviewer sees it in the PR.
- Section 4 does not apply. This stage does not stop at its own boundary: it
  loads, reads completely and executes
  `../plan-code/SKILL.md`, and the run continues
  through `plan-code` and on into `test`, `code`, `prepare-pr` and
  Documentation. A run stops at the recipe's end or at a one-way door, never
  at a phase boundary.

### Ending a run

Only if this stage is where the run stops — a frontier question with no
reasonable default, such as conflicting requirements in the source ticket
or a fact no tool in this session can find:

1. Set `runStatus: blocked` and `runQuestion` to the id of the entry you
   wrote in `## Open Questions`. Leave `runNext` as `evaluate-ticket`: that
   is what a resume re-runs.
2. Log the stop to `## Decisions`.

## Stage rules

When this skill's prompt carries a `Stage rules:` line, a driver such as
`assembly-line` or `recipe-relay` already read them: follow those and read
nothing more. Run on its own, read them before step one, as
`../../foundations/setup/references/config.md` says:
`cat .bosi-skills/evaluate-ticket.md ~/.bosi-skills/evaluate-ticket.md 2>/dev/null`, the current
folder first, then `$HOME`, and take the body, its `## Guidance` and
`## Learnings`. A rule there beats this skill's default, never a stop
condition, and the current folder's file wins over `$HOME`'s. Paste the rules
under a `Stage rules:` line at the end of every sub-agent prompt this skill
writes. No body means no rules.
