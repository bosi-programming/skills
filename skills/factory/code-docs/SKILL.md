---
name: code-docs
description: Close a delivered change out — ask whether it is worth documenting, write the docs where the team keeps them, mark the work card delivered, record it in the tracker and run work-summary. The last stage, after prepare-pr. Runs alone on a work card, or with no card finds or makes one. Use when someone wants a finished change documented and closed out, or this stage redone on a card.
---

# code-docs

The last stage. This one ends the run when no stage follows it, not with a
session-break menu but with a plain close. When the prompt holds a
`Next stage:` line, a stage follows and this one leaves the run open.

`feature-recipe` and `recipe-relay` run this stage through this skill, and it
also runs alone.

## Input

The path to a work card, the markdown file that carries a task from one stage
to the next. Its shape is `../feature-recipe/references/recipe-card-template.md`.
The stage reads the card's `## Problem`, `## Solution` and `## PR`.

With no card, load, read completely and execute
`../feature-recipe/phases/phase-0-start.md`. It finds the card for the task or
makes one, then routes back here. A card with neither `prepare-pr` nor
`plating` in `phasesCompleted` has no PR yet: Phase 0 routes it to the stage it
still needs.

## Output

The same work card, with this stage's parts written:

- The docs, where section 1 settled, when the change is worth documenting.
- `## Decisions` — a final line for the stage.
- Frontmatter — `phase` set to `code-docs`, `status` set to `delivered`
  only when the prompt holds no `Next stage:` line, `lastTouched`, and `code-docs` appended to `phasesCompleted`.

## Settings

Resolve two keys from the settings folder as
`../../foundations/setup/references/config.md` describes, without opening that file:
`cat .bosi-skills/feature-recipe.md ~/.bosi-skills/feature-recipe.md 2>/dev/null`, current
folder first, then `$HOME`, then the default:

- `feature-recipe.docsDestination` — where docs go. Default `''`: work it out
  as section 1 says. A destination: docs go there. `none` (exact, case-sensitive):
  never write docs; sections 1 and 2 skip, without asking.
- `feature-recipe.runWorkSummary` — whether section 4 runs. Default `true`.

## 1. Ask if this needs documenting

If `feature-recipe.docsDestination` is `none`, skip this section and section 2
without asking, in every mode; section 3 reports `no docs — docsDestination none`.

Ask the user whether this feature is worth documenting for the team, and
respect a no — this step is optional. If yes and `feature-recipe.docsDestination`
is set, that is where the docs go; say so and don't ask. Otherwise work out
where this team already keeps docs: notice it from the project's own conventions (a `docs/`
folder, a documented convention in a README or CONTRIBUTING file) if it's
evident, or ask if it isn't. Don't assume any particular destination and
don't force a choice between named systems — wherever this team's docs
already live is the right place.

## 2. Draft it there

Draft documentation covering what the feature does, how it works, and how
to use it, pulled from the work card's Problem and Solution sections plus
the PR link. Get the user's approval, then write it to wherever step 1
settled on.

## 3. Close out

Update the frontmatter — `phase: 'code-docs'`, append `code-docs` to
`phasesCompleted`, `status: 'delivered'` only when the prompt holds no
`Next stage:` line, `lastTouched`. Append a final line to `## Decisions`.

If the task came from a tracker, record there that it's done.

Present a short delivery summary: what was built, the PR link, where the
docs landed, or "no docs" and why, and the work card's own path as the full
record of how it got there.

## 4. Summarize the session

Skip this section when `feature-recipe.runWorkSummary` is `false`.

If the session has a `work-summary` skill, run it last, once the card and
the tracker are up to date. Name the work after the work card's task. If
there is no such skill, skip this without saying so.

Tell the user the work is done. Don't offer a New session / Continue menu —
there's no next stage to route to.

## Headless

Read `../feature-recipe/references/headless.md`. In a headless run:

- Set `runNext: code-docs` as you start.
- Section 1's question is taken, not asked: take the recommendation and log it
  `unattended:`. This stage stays optional, so a night run with no docs
  destination in the settings or the project skips it. A skip is still a
  call taken alone: log it `unattended: docs skipped — <reason>`. With
  `docsDestination` set to `none`, log
  `unattended: docs skipped — docsDestination none`.
- Section 2's draft, when there is one to write, is written without waiting.
- Section 3's tracker update is skipped where no tracker is available, and the
  card says the external update is pending rather than inventing one.
- Section 4 runs `work-summary` when the skill exists, named after the
  card's task. If it would still have to ask something, skip it and log
  `unattended: work-summary skipped — <reason>` to `## Decisions`.

### Ending a run

With a `Next stage:` line in the prompt, a stage follows this one: leave
`status`, `runStatus`, `runNext` and `runQuestion` as they are, since the stage
that ends the line writes the end. Log the delivery to `## Decisions`.

Otherwise this stage ends the run and writes the record:

1. Set `runStatus: terminal`, `runNext: none`, `runQuestion: ''` in the
   frontmatter, only when the prompt holds no `Next stage:` line.
2. Log the delivery to `## Decisions`.

## Stage rules

When this skill's prompt carries a `Stage rules:` line, a driver such as
`assembly-line` or `recipe-relay` already read them: follow those and read
nothing more. Run on its own, read them before step one, as
`../../foundations/setup/references/config.md` says:
`cat .bosi-skills/code-docs.md ~/.bosi-skills/code-docs.md 2>/dev/null`, the current
folder first, then `$HOME`, and take the body, its `## Guidance` and
`## Learnings`. A rule there beats this skill's default, never a stop
condition, and the current folder's file wins over `$HOME`'s. Paste the rules
under a `Stage rules:` line at the end of every sub-agent prompt this skill
writes. No body means no rules.
