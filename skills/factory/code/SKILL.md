---
name: code
description: "Implement a planned ticket against its failing tests, then run scoped quality checks. Use after test or to redo implementation on a card."
---

# code

Make the branch's tests pass. Verification gates `prepare-pr`: no PR until it passes.
Run alone or via `feature-recipe` or `recipe-relay`. Recommend auto-accept-edits
if not already enabled; continue regardless. Pause only for section 4.

## Input

Path to a work card matching `../feature-recipe/references/recipe-card-template.md`.
Read `## Solution`, `## Implementation Plan`,
`## Interfaces`, `## TDD Test Mapping` and the Testing and Config sections.

Without a card, read and run `../feature-recipe/phases/phase-0-start.md` in full
to find or create it and return here. A card with no `test` in `phasesCompleted`
has no tests yet: Phase 0 routes it to `../test/SKILL.md` first.

## Output

Update the same work card:

- Code on the branch, committed, with the mapped tests passing.
- `## TDD Test Mapping` — any case added for a gap the code turned up.
- `## Quality Gate Results` — the review's `Reviewed:` line and
  `Not verified:` entries, judgement calls, what passed, and what is deferred
  to CI and why.
- `## Signals` — `no-screen-change — code — <evidence>` when the change
  touches no surface a person sees, and `touches-security — code —
  <evidence>` when the diff touches auth, sessions, permissions, secrets,
  crypto, parsing of outside input, or adds or bumps a dependency.
- `## Decisions` — one line for the stage, and any deviation from the plan.
- `## Open Questions` — any gap nothing could settle.
- Frontmatter — `phase` set to `code`, `code` appended to `phasesCompleted`
  once, even on a redo, `lastTouched` updated.

## Beside test

With `Repo context:`, the parallel writer uses only non-test metadata; it never opens tests or shares its changes.

When running alongside `test` on the same branch, do only sections 1 and 2,
without opening, adding or running tests. Commit only your files with
`git commit -- <paths>` and return. After both writers finish, the driver
restarts here at section 2 step 2 to make the tests pass and finish the stage.
If all tests pass and the prompt says `Checks only: start at section 6`,
run only sections 6 and 7; write code only to fix failed checks.

## 1. Find the standards

Use `Repo context:` even if starting at section 2 or 6. Save newly verified rules or scoped commands per `../../quality/code-standards/references/repo-context.md`. Forward the context line and read instruction to the section 5 reviewer.

Before writing, find the repo's documented standards (`CODING_STANDARDS.md`,
`CONTRIBUTING.md`, etc.); they win conflicts. Always load `code-standards`
from `../../quality/code-standards/SKILL.md` or by name if elsewhere.
Read all standards files this change could violate; skip the rest.

## 2. Write the code

`test` (`../test/SKILL.md`) supplied failing tests for `## TDD Test Mapping`.
For each Implementation Plan step in order:

1. Implement to the standards above. Apply and record Testing/Config changes as due.
2. Run the mapped tests. Make them pass by fixing code, not tests, unless a
   test contradicts `## Interfaces` or Acceptance Criteria. For uncovered
   behaviour, write a failing test, confirm failure, fix and add the case to
   `## TDD Test Mapping`.
3. Commit.
4. Log deviations, judgement calls and any revised plan for section 7. Keep going.

## 3. Confirm it actually behaves

Run the app or affected surface and verify actual behaviour against the Acceptance Criteria.

## 4. Check in once, with everything

If section 2 logged decisions, present them in one message, get user input and
apply it. Otherwise note "no deviations" and proceed directly to review.

## 5. Run the review

Only a driver prompt line `Review owner: review-fix` defers this section to the scheduled PR review, including in headless mode. Record `review deferred to review-fix` in `## Quality Gate Results`, not a pass. Run all scoped checks in section 6 and close normally. Without that handoff, keep the standalone review below.

Run `better-code-review` with `--headless` and `--caller-tests` on the change
in a sub-agent (locally via Skill tool if unavailable). Get the report as the
result. In the same turn, without asking, triage by axis and proceed to section 6:

- **Standards** — fix documented violations; log baseline-smell judgement calls
  to `## Quality Gate Results` without acting on them.
- **Spec** — fix "missing requirement" and "implemented but wrong". Never
  auto-delete intentional work for "scope creep"; log it for the user instead.
- **Tests** — fix hard violations, log judgement calls without acting, and write
  each missing test, failing first where possible. `--caller-tests` leaves
  `missing test` findings unprobed: a new test passing on unchanged code
  disproves the finding. Remove that test and log the cut.

Put all these logs in `## Quality Gate Results`. Preserve the review's scoped
test, lint and type-check evidence (`ran`, `read` or `no` per finding): copy
`Reviewed:` and every `Not verified:` entry there.

## 6. Run the project's checks

Run the project's tests, lint and type-check, scoped to the files changed
against the base branch. Only when section 5 ran in this invocation and `HEAD` is still the commit on the review's
`Reviewed:` line, run only what the review lists as not verified.

Never run a full-project lint or type-check: it freezes machines. Where the
project cannot scope a check, write it to `## Quality Gate Results` as
deferred to CI, with the reason, and do not claim it ran. Fix each failure and
run the checks again until each one passes or is deferred.

## 7. Close the stage

Follow `## Writing the card`. Summarize implementation against the plan and
record all Output fields, including `## Quality Gate Results` (passes, CI
deferrals and reasons), one stage line in `## Decisions` and the applicable
`## Signals` from Output: `no-screen-change — code — <evidence>` and
`touches-security — code — <evidence>`. Set `phase: 'code'`, append `code`
to `phasesCompleted` only once and update `lastTouched`.

## Writing the card

Buffer all changes in memory and the decisions log until section 7. Then reread
the card and use one `Write` for all sections and frontmatter. Never `Edit` the card
piecemeal. Only `runNext: code` in headless mode may be written earlier.

## 8. Stage done

This menu only appears once every local check passes or is honestly marked
deferred — not before.

> **Stage done. [N] New session (recommended) — resume the next stage fresh. [C] Continue here.**

**N:** confirm the card is saved. Tell the user to repeat the trigger phrase
in a new session, then end.

**C:** load, read completely, and execute `../refactor/SKILL.md`. The
`refactor` stage is required after this one; it hands on to `prepare-pr`.

## Headless

The driver already loaded `../feature-recipe/references/headless.md`:

- Start with `runNext: code` for recovery.
- Section 4: take the recommendation without asking; log it to `## Decisions` as `unattended:`.
- Section 5: unless deferred to `review-fix`, run `better-code-review` with
  `--headless` and `--caller-tests`. Log scope creep as `unattended:`; leave
  the code intact. Stop rather than cross a one-way door.
- Sections 6 and 7 still apply in full, including checks, fixes, `## Quality Gate Results` and frontmatter.
- Skip section 8. Read and run `../refactor/SKILL.md` in full. Continue through
  `refactor`, `prepare-pr` and Documentation to recipe end or a one-way door,
  never stopping between stages.

### Ending a run

Only on a stop here:

1. Set `runStatus: needs-input` for a one-way door or `blocked` for an external
   dependency. Set `runQuestion` to the new `## Open Questions` entry's id.
   Keep `runNext` at `code` for resume.
2. Log the stop to `## Decisions`.

## Stage rules

Follow the prompt's `Stage rules:` without rereading. Otherwise, before step one,
run `cat .bosi-skills/code.md ~/.bosi-skills/code.md 2>/dev/null`
and apply `## Guidance` and `## Learnings` per `../../foundations/setup/references/config.md`.
These rules override defaults, not stop conditions. Append them under `Stage rules:`
to every sub-agent prompt.
