---
name: evaluate-ticket
description: "Clarify a ticket’s problem, goal, success measure and acceptance criteria on the work card before designing the solution."
---

# evaluate-ticket

Understand the task and the code it lands on before anything gets designed.

Run alone or via `feature-recipe` or `recipe-relay`.

## Input

Path to a work card matching `../feature-recipe/references/recipe-card-template.md`.

Without a card, read and run `../feature-recipe/phases/phase-0-start.md` in full
to find or create it and return here.

## Output

Update the same work card:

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

The driver already loaded `../feature-recipe/references/headless.md`:

- Start with `runNext: evaluate-ticket` for recovery.
- Section 2: grill for Complex, Undefined or uncertain tasks. Log skips to
  `## Decisions` as `unattended: grill-me skipped — <reason>`.
- When grilling, build the design tree using the recommended answer at each
  frontier without asking. Log settled answers to `## Decisions` as
  `unattended:`, one line per dimension, not per question.
- Keep sections 1 and 3: load the task, write `## Problem` and `## Goal & measure`
  from it and the settled tree, and update the tracker if available.
- Omit unsupported Goal & measure bullets without stopping. Log each to
  `## Decisions` as `unattended: goal & measure gap — <what is missing>`.
- Skip section 4. Read and run `../plan-code/SKILL.md` in full. Continue through
  `plan-code`, `test`, `code`, `prepare-pr` and Documentation to recipe end or
  a one-way door, never stopping between phases.

### Ending a run

Only if this stage is where the run stops — a frontier question with no
reasonable default, such as conflicting requirements in the source ticket
or a fact no tool in this session can find:

1. Set `runStatus: blocked` and `runQuestion` to the id of the entry you
   wrote in `## Open Questions`.
   Keep `runNext` at `evaluate-ticket` for resume.
2. Log the stop to `## Decisions`.

## Stage rules

Follow the prompt's `Stage rules:` without rereading. Otherwise, before step one,
run `cat .bosi-skills/evaluate-ticket.md ~/.bosi-skills/evaluate-ticket.md 2>/dev/null`
and apply `## Guidance` and `## Learnings` per `../../foundations/setup/references/config.md`.
These rules override defaults, not stop conditions. Append them under `Stage rules:`
to every sub-agent prompt.
