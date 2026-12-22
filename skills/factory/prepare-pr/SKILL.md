---
name: prepare-pr
description: "Prepare and open a PR for a completed work card. Choose delivery strategy, draft the description, attach screenshots and handle CI."
---

# prepare-pr

Open **at most one PR per run**. Revisit per chunk after the previous PR
merges. Never stack unless the driver specifies a base branch (e.g. for a
blocked `open-restaurant` sub-issue); then stack on it and use it throughout.

Run alone or via `feature-recipe` or `recipe-relay`.

## Input

Path to a work card matching `../feature-recipe/references/recipe-card-template.md`.
The stage reads the commits on the branch, and the card's `## Goal & measure`,
`## Acceptance Criteria`, `## Testing Strategy`, `## Quality Gate Results` and
`## PR Delivery Strategy`.

Without a card, read and run `../feature-recipe/phases/phase-0-start.md` in full
to find or create it and return here. A card with neither `tasting` nor `code` in
`phasesCompleted` has not passed the quality gate: Phase 0 routes it to the
stage it still needs.

## Output

Update the same work card:

- `## PR Delivery Strategy` — one PR, or the chunks, each `pending`, `opened` or `merged`.
- `## PR` — the PR link and delivery notes, one entry per chunk.
- `## Decisions` — one line for the stage.
- `## Open Questions` — any gap nothing could settle.
- Frontmatter — `phase` set to `prepare-pr`, `status` set to `pr-created`,
  `prUrl`, `lastTouched`, and `prepare-pr` appended to `phasesCompleted` once,
  even on a redo or a later chunk.

## 1. Decide the PR delivery strategy

If `## PR Delivery Strategy` is populated, skip to section 1a. Otherwise,
measure the entire diff against base (files and lines changed):

- Within roughly 500 lines and 10 files, record a single PR and go to section 2.
- Otherwise propose independently reviewable, single-purpose chunks within
  those limits. Revise and re-present until confirmed. Record approved chunks
  in `## PR Delivery Strategy`, each `pending`.
- If indivisible (e.g. atomic migration), ask the user why, record their
  justification there and proceed with one PR.

## 1a. Pick up the next chunk

Only for chunks already in `## PR Delivery Strategy`: check the latest `opened` PR. If unmerged,
report and stop. Otherwise mark it `merged` and proceed to section 2 for the
next `pending` chunk only. Branch from updated base, not the merged branch.

## 2. Self-review the diff

Review the active chunk (or unsplit diff) against base for quality, repo patterns,
debug code, TODOs, error handling and inline documentation needs. Fix small issues now.

## 3. Draft the description

If available, run `pr-description` (Skill tool) on the diff, commits and task
source. Add the card's goal & measure, acceptance criteria and testing steps.
Otherwise draft from the card with those details, what changed and why, and
source links. Get user approval before opening anything.

## 4. Open the PR

Open the pull request with the approved title and description. If `code`
deferred any verification to CI, open it as a draft so the full suite runs
there. If this is a chunked delivery, mark the active chunk `opened` in
`## PR Delivery Strategy`.

## 4a. Attach the screenshots

Use only existing captures from the user, `code` or `recipe-relay`'s
`{scratch}/ui-review/`. Skip if none; never take new ones or substitute mocks.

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

If the driver specifies review next, skip this section and return once open:
the driver waits for CI after review and fixes.

Otherwise green CI is mandatory for readiness. Monitor checks. On failure,
diagnose, propose a fix, get approval, apply, push and repeat until green.
Then promote a draft to ready.

## 6. Get it in front of reviewers

Link the PR at the task source if any and mark the task in review. Route to
reviewers per team practice using available session tools; otherwise ask the user who should review.

## 7. Close the stage

Append the PR link and delivery notes for this run's chunk to `## PR` —
append, don't overwrite; a chunked delivery accumulates one entry per chunk
across multiple runs of this stage. Append one line to `## Decisions`.
Update the frontmatter — `phase: 'prepare-pr'`, append `prepare-pr` to
`phasesCompleted` once (not again on a redo or a later chunk),
`status: 'pr-created'`, `prUrl` (the latest chunk's, or the only PR's),
`lastTouched`.

## 8. Stage done

If `## PR Delivery Strategy` has a `pending` chunk, explain that it must wait
for this PR to merge and end without a menu. The same trigger phrase in a new
session resumes the next chunk via Phase 0. Otherwise show:

> **Stage done. [N] New session (recommended) — resume the next stage fresh. [C] Continue here.**

**N:** confirm the card is saved. Tell the user to repeat the trigger phrase
in a new session, then end.

**C:** load, read completely, and execute `../code-docs/SKILL.md`.

## Headless

The driver already loaded `../feature-recipe/references/headless.md`:

- Start with `runNext: prepare-pr`.
- Sections 1 and 3: take recommended split and description without asking; log `unattended:`.
- Section 4: always open a draft, even without `code` deferrals. Mark the chunk `opened`.
- Section 4a: attach available screenshots without asking; log filenames or none as `unattended:`.
- Section 5: wait for CI without promoting. Follow the same diagnose-and-fix
  loop; stop if a fix needs a person.
- Section 6: record link and required reviewers on the card only. Note pending
  external update in `## PR`.
- Section 8: stop only if another chunk must await merge. Never merge.
  Otherwise read and run `../code-docs/SKILL.md` in full.

### Ending a run

Only on a stop here:

1. Set `runStatus: needs-input` for a one-way door or `blocked` for an external
   dependency. Set `runQuestion` to the new `## Open Questions` entry's id.
   Keep `runNext` at `prepare-pr` for resume.
2. Log the stop to `## Decisions`.

## Stage rules

Follow the prompt's `Stage rules:` without rereading. Otherwise, before step one,
run `cat .bosi-skills/prepare-pr.md ~/.bosi-skills/prepare-pr.md 2>/dev/null`
and apply `## Guidance` and `## Learnings` per `../../foundations/setup/references/config.md`.
These rules override defaults, not stop conditions. Append them under `Stage rules:`
to every sub-agent prompt.
