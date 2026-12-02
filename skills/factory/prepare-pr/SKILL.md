---
name: prepare-pr
description: Get the change ready for review — decide the PR delivery strategy, draft the description, open the PR, attach screenshots, wait for CI and fix it, and get it in front of reviewers. The build stage after code. Runs alone on a work card, or with no card finds or makes one. Use when someone wants the PR for a finished change opened and carried to review, or this stage redone on a card.
---

# prepare-pr

Get the change ready to hand off for review. This stage opens **at most one
PR per run**, and by default never stacks PRs: it only starts the next after
the previous one merges. A chunked delivery revisits this stage multiple
times — once per chunk.

When a driver names a base branch for the PR, such as `open-restaurant` does
for a sub-issue blocked by an unmerged one in the same repo, the PR targets
that branch and stacks on it. The base branch below is then that branch.

`feature-recipe` and `recipe-relay` run this stage through this skill, and it
also runs alone.

## Input

The path to a work card, the markdown file that carries a task from one stage
to the next. Its shape is `../feature-recipe/references/recipe-card-template.md`.
The stage reads the commits on the branch, and the card's `## Goal & measure`,
`## Acceptance Criteria`, `## Testing Strategy`, `## Quality Gate Results` and
`## PR Delivery Strategy`.

With no card, load, read completely and execute
`../feature-recipe/phases/phase-0-start.md`. It finds the card for the task or
makes one, then routes back here. A card with neither `tasting` nor `code` in
`phasesCompleted` has not passed the quality gate: Phase 0 routes it to the
stage it still needs.

## Output

The same work card, with this stage's parts written:

- `## PR Delivery Strategy` — one PR, or the chunks, each `pending`, `opened` or `merged`.
- `## PR` — the PR link and delivery notes, one entry per chunk.
- `## Decisions` — one line for the stage.
- `## Open Questions` — any gap nothing could settle.
- Frontmatter — `phase` set to `prepare-pr`, `status` set to `pr-created`,
  `prUrl`, `lastTouched`, and `prepare-pr` appended to `phasesCompleted` once,
  even on a redo or a later chunk.

## 1. Decide the PR delivery strategy

Only runs the first time this stage is entered for this card (`## PR
Delivery Strategy` is still empty) — otherwise skip to section 1a.

Measure the whole accumulated diff's size (files + lines changed) against
the base branch. If it's within roughly 500 lines and 10 files, record that
it's a single PR and move to section 2.

Otherwise, propose split points from the diff, grouping into PR-sized
chunks at or under that size, each with a single clear purpose, each
independently reviewable. Present the chunks, get the user's confirmation or
adjust and re-present, then write the confirmed chunks to
`## PR Delivery Strategy`, every chunk starting `pending`.

If splitting genuinely isn't feasible — an atomic migration, an indivisible
refactor — ask the user to say why, record that justification in
`## PR Delivery Strategy`, and proceed as a single PR anyway.

## 1a. Pick up the next chunk

Only runs when `## PR Delivery Strategy` already lists chunks from a prior
run of this stage.

Find the most recent chunk marked `opened` and check whether its PR has
merged. If it hasn't, say so and stop — there's nothing to do until it does.
If it has, mark it `merged`, then move to section 2 scoped to the next
`pending` chunk only — branched from the now-updated base branch, not
stacked on the merged one.

## 2. Self-review the diff

Read through the diff for the active chunk (or the whole diff, for an
unsplit delivery) against the base branch: code quality and consistency with
the codebase's own patterns, leftover debug code or TODOs, error handling,
anything worth documenting inline. Fix small things now rather than carrying
them into review.

## 3. Draft the description

Use the `pr-description` skill (Skill tool) if it's available in this session to generate a draft
from the diff, the commits, and whatever the task came from, then round it
out with the goal & measure, the acceptance criteria and the testing steps
from the work card. Otherwise draft it manually from the work card: what
changed and why, the goal & measure, the acceptance criteria it satisfies,
how to test it, links back to wherever the task lives. Get the user's approval before opening anything.

## 4. Open the PR

Open the pull request with the approved title and description. If `code`
deferred any verification to CI, open it as a draft so the full suite runs
there. If this is a chunked delivery, mark the active chunk `opened` in
`## PR Delivery Strategy`.

## 4a. Attach the screenshots

Gather the screenshots of the change this run already has: the ones the
user gave, the ones `code` took, or the ones in `recipe-relay`'s
`{scratch}/ui-review/` when it ran the UI review. If there are no screenshots, skip this
section; never take new ones here or stand in a mock for a real capture.

Upload them with `gh pr edit`, one `--attach` per file, each with alt text
saying which state it shows:

```bash
gh pr edit <pr> --attach './empty-state.png#<alt text>' --attach './error-state.png#<alt text>'
```

To place an image in a given part of the description, write
`![<alt text>](./empty-state.png)` there in the approved body and pass that
body with `--body-file` in the same command: `gh` swaps the local path for
the uploaded file. Without a body flag, it appends the images to the end.

If some uploads fail, `gh` still updates the PR with the rest and exits
non-zero. Retry only the ones that failed, then open the PR and check every
image shows.

## 5. Wait for CI

This is a hard gate — the PR isn't ready for review until CI is green.
Monitor the checks; if any fail, diagnose, propose a fix, apply it once
approved, push, and re-monitor. Repeat until everything's green. Once it is,
promote a draft PR to ready.

When a driver's prompt says its review runs next, skip this section: the
stage returns once the PR is open, so the review starts without waiting on
CI. The driver waits for CI after its review, since the review's fixes push
new commits that CI has to run on anyway.

## 6. Get it in front of reviewers

Record the PR link wherever the task's source lives, if it has one, marking
the task as in review. Then get the PR in front of the right reviewers
however this team normally does that — if a tool already in this session
handles that (an owners-based routing skill, a review-request command,
whatever), use it; otherwise ask the user who should review it.

## 7. Close the stage

Append the PR link and delivery notes for this run's chunk to `## PR` —
append, don't overwrite; a chunked delivery accumulates one entry per chunk
across multiple runs of this stage. Append one line to `## Decisions`.
Update the frontmatter — `phase: 'prepare-pr'`, append `prepare-pr` to
`phasesCompleted` once (not again on a redo or a later chunk),
`status: 'pr-created'`, `prUrl` (the latest chunk's, or the only PR's),
`lastTouched`.

## 8. Stage done

If `## PR Delivery Strategy` still has a `pending` chunk, there's nothing
further to do in this session — the next chunk can't open until this one
merges. Tell the user that, and end here regardless of what they'd normally
pick; resuming later (same trigger phrase, new session) will pick up the
next chunk automatically via Phase 0.

Otherwise, every chunk (or the single PR) is open — show the usual menu:

> **Stage done. [N] New session (recommended) — resume the next stage fresh. [C] Continue here.**

**N:** confirm the card is saved, tell the user to resume with the same
trigger phrase in a new session. End the session.

**C:** load, read completely, and execute `../code-docs/SKILL.md`.

## Headless

`../feature-recipe/references/headless.md` holds the rules for a headless run. Read it. A night run plates; it does not ship:

- Set `runNext: prepare-pr` as you start.
- Section 1's chunk split and section 3's PR description are taken, not asked:
  take the recommendation and log it `unattended:`.
- Section 4 opens the PR as a draft regardless of whether `code` deferred
  anything to CI, and marks the chunk `opened` as usual.
- Section 4a attaches the screenshots the run has without asking, and logs
  `unattended:` with the files it attached, or that there were none.
- Section 5 waits for CI and does not promote. Readiness is the morning's call,
  not a recommendation's. A red CI takes the same diagnose-and-fix loop as
  interactive; a fix that needs a person stops the run.
- Section 6 records the PR link and the reviewers it needs on the card, and says
  in `## PR` that the external update is pending. A night run usually has no
  tracker or review tool at all, and that record is the whole of it.
- Section 8 applies only to a chunked delivery whose next chunk cannot open
  until this one merges. That is a stop — merging is not the run's to do.
- Otherwise the run loads, reads completely and executes
  `../code-docs/SKILL.md`.

### Ending a run

Only if this stage is where the run stops:

1. Set `runStatus: needs-input` for a one-way door or `blocked` for something
   external that has to change, and `runQuestion` to the id of the entry you
   wrote in `## Open Questions`. Leave `runNext` as `prepare-pr`: that is what a
   resume re-runs.
2. Log the stop to `## Decisions`.

## Stage rules

When this skill's prompt carries a `Stage rules:` line, a driver such as
`assembly-line` or `recipe-relay` already read them: follow those and read
nothing more. Run on its own, read them before step one, as
`../../foundations/setup/references/config.md` says:
`cat .bosi-skills/prepare-pr.md ~/.bosi-skills/prepare-pr.md 2>/dev/null`, the current
folder first, then `$HOME`, and take the body, its `## Guidance` and
`## Learnings`. A rule there beats this skill's default, never a stop
condition, and the current folder's file wins over `$HOME`'s. Paste the rules
under a `Stage rules:` line at the end of every sub-agent prompt this skill
writes. No body means no rules.
