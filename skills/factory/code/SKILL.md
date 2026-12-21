---
name: code
description: Write the code for a ticket against the tests `test` wrote, make them pass, and hold it at a hard gate (better-code-review plus the project's scoped tests, lint and type-check) until every check passes or is deferred to CI. Stage after test. Use to write and check a planned, tested ticket's code, or to redo this stage on a card.
---

# code

Turn the tests on the branch into passing code, then verify it before anything
leaves for review. The second half is a hard gate: `prepare-pr` opens no PR
until everything here passes.

`feature-recipe` and `recipe-relay` run this stage through this skill, and it
also runs alone. Once it starts, it runs to its end without stopping for user
input except the one check-in in section 4 — recommend the user switch to
auto-accept-edits mode if they haven't already, then continue regardless of
their answer.

## Input

The path to a work card, the markdown file that carries a task from one stage
to the next. Its shape is `../feature-recipe/references/recipe-card-template.md`.
The stage reads the card's `## Solution`, `## Implementation Plan`,
`## Interfaces`, `## TDD Test Mapping` and the Testing and Config sections.

With no card, load, read completely and execute
`../feature-recipe/phases/phase-0-start.md`. It finds the card for the task or
makes one, then routes back here. A card with no `test` in `phasesCompleted`
has no tests yet: Phase 0 routes it to `../test/SKILL.md` first.

## Output

The same work card, with this stage's parts written:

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

When a driver runs this stage beside `test`, at the same time and on the same
branch, it is the code writer. It runs sections 1 and 2 only, minus the step
that runs the tests: it never opens a test file, and it does not add tests. It
writes the code, commits only the files it wrote, with `git commit -- <paths>`,
so a test file the test writer staged stays out, and returns. The
driver runs this skill again once both writers are done, from step 2 of
section 2, to make the tests pass and run the rest of the stage.
When every test already passes, the driver's prompt says `Checks only: start
at section 6` instead: run sections 6 and 7 only, and write code only to fix
a failing check.

## 1. Find the standards

Use `Repo context:` even if starting at section 2 or 6. Save newly verified rules or scoped commands per `../../quality/code-standards/references/repo-context.md`. Forward the context line and read instruction to the section 5 reviewer.

Before writing anything, find what governs style and structure here: the
repo's own documented standards (a `CODING_STANDARDS.md`, `CONTRIBUTING.md`,
or whatever it documents), if any — these win wherever they conflict with
what follows. Always load the bundled `code-standards` skill too, whether or
not the repo has its own — from `../../quality/code-standards/SKILL.md`, or by name if
that path isn't where it lives — and read the files that govern the kind of
code this task touches; skip the ones it can't violate.

## 2. Write the code

The tests are already on the branch: `test` (`../test/SKILL.md`) wrote every
case in `## TDD Test Mapping` and saw each one fail.

Work through the Implementation Plan one step at a time. For each step:

1. Make the implementation change, holding it against the standards found
   above as you write, not as an afterpass once it's done.
2. Run the tests this step maps to (from `## TDD Test Mapping`) and confirm
   they now pass. Fix the code, not the test, unless the test contradicts
   `## Interfaces` or the Acceptance Criteria. If a gap turns up — behavior
   the existing tests don't cover — write a test for it, confirm it fails,
   then close the gap, and add the case to `## TDD Test Mapping`.
3. Commit.
4. If anything deviated from the plan or needed a judgement call, append it
   to a running decisions log — don't stop, keep implementing. If the plan
   itself needs to change, note the new plan in that log rather than quietly
   drifting from it; section 7 writes it to the card.

Apply config changes from the Testing/Config sections of the card as they
come up in the plan, and note what was changed.

## 3. Confirm it actually behaves

Once implementation is done, run the app or the affected surface and confirm
the change behaves the way the Acceptance Criteria describe — this is
checking the real thing works, not just that the tests are green.

## 4. Check in once, with everything

If the decisions log from section 2 has entries, present it to the user in
one message, get their input, and apply anything they flag. If the log is
empty, don't wait for a reply — note "no deviations" and fall straight
through to the review.

## 5. Run the review

Only a driver prompt line `Review owner: review-fix` defers this section to the scheduled PR review, including in headless mode. Record `review deferred to review-fix` in `## Quality Gate Results`, not a pass. Run all scoped checks in section 6 and close normally. Without that handoff, keep the standalone review below.

Run `better-code-review` with `--headless` and `--caller-tests` against the change in a sub-agent,
and take its report back as the sub-agent's result. With no sub-agent tool,
invoke it here (Skill tool). The report is input to this stage, not its end:
in the same turn, triage its findings by axis without waiting for the user,
then go on to section 6:

- **Standards** — better-code-review already separates hard violations
  (documented-standard breaches) from judgement calls (baseline-smell
  heuristics). Fix the hard violations; log judgement calls to
  `## Quality Gate Results` rather than acting on them.
- **Spec** — fix "missing requirement" and "implemented but wrong" findings
  autonomously. Never auto-remove code for a "scope creep" finding —
  deleting work that was deliberately written is a one-way door; log those
  to `## Quality Gate Results` for the user instead.
- **Tests** — fix the hard violations and write each missing test, failing
  first where the behaviour allows it. Log judgement calls to
  `## Quality Gate Results` rather than acting on them. With `--caller-tests`
  the review did not probe its `missing test` findings, so that failing test
  is the proof: a new test that already passes on the unchanged code means
  the finding was wrong. Cut it and log the cut to `## Quality Gate Results`.

The review already ran the project's scoped tests, lint and type-check at the
commit on its `Reviewed:` line, and tags each finding `ran`, `read` or `no`.
Keep that result: copy the `Reviewed:` line and every `Not verified:` entry to
`## Quality Gate Results`.

## 6. Run the project's checks

Run the project's tests, lint and type-check, scoped to the files changed
against the base branch. Only when section 5 ran in this invocation and `HEAD` is still the commit on the review's
`Reviewed:` line, run only what the review lists as not verified.

Never run a full-project lint or type-check: it freezes machines. Where the
project cannot scope a check, write it to `## Quality Gate Results` as
deferred to CI, with the reason, and do not claim it ran. Fix each failure and
run the checks again until each one passes or is deferred.

## 7. Close the stage

Write the card once, as `## Writing the card` says. Summarize what was implemented against the Implementation Plan. Write the
results — what passed, what's deferred to CI and why — to
`## Quality Gate Results`. When the change touches no surface a person sees,
write `no-screen-change — code — <evidence>` to `## Signals`. When the diff touches
auth, sessions, permissions, secrets, crypto, parsing of outside input, or adds or
bumps a dependency, write `touches-security — code — <evidence>` to `## Signals`.
Append one line to `## Decisions`.
Update the frontmatter — `phase: 'code'`, append `code` to `phasesCompleted` (once, even
on a redo), `lastTouched`.

## Writing the card

Until section 7, keep every card change in the decisions log and in memory:
the plan changes, test cases added, review results, check results, signals and
decisions. Read the card again at section 7 and write it back with one `Write`
that carries every section this stage changes and the frontmatter. Never `Edit`
the card section by section; each edit is a turn. The one write before section
7 is `runNext: code` in a headless run, so a run that dies mid-stage can be
resumed.

## 8. Stage done

This menu only appears once every local check passes or is honestly marked
deferred — not before.

> **Stage done. [N] New session (recommended) — resume the next stage fresh. [C] Continue here.**

**N:** confirm the card is saved, tell the user to resume with the same
trigger phrase in a new session. End the session.

**C:** load, read completely, and execute `../refactor/SKILL.md`. The
`refactor` stage is required after this one; it hands on to `prepare-pr`.

## Headless

In a headless run (`../feature-recipe/references/headless.md`, which the driver already loaded):

- Set `runNext: code` as you start, so a run that dies here can be picked up
  from the card.
- Section 4's check-in is taken, not asked: take the recommendation, log it to
  `## Decisions` prefixed `unattended:`, and keep going.
- Unless handed off to `review-fix`, section 5 runs `better-code-review` with `--headless` and `--caller-tests`, so the review asks
  nothing and returns its findings as text.
- Section 5's scope-creep findings are logged with `unattended:` and the code
  they describe stays where it is. Deleting work on a recommendation is a
  one-way door, and a run stops for those rather than opening them.
- Sections 6 and 7 are unchanged: run the scoped checks, fix what fails,
  write `## Quality Gate Results` — including what was deferred to CI and
  why — and update the frontmatter.
- Section 8 does not apply. This stage does not stop at its own boundary: it
  loads, reads completely and executes `../refactor/SKILL.md`, and the run
  continues through `refactor`, `prepare-pr` and Documentation. A run stops at the
  recipe's end or at a one-way door, never at a stage boundary.

### Ending a run

Only if this stage is where the run stops:

1. Set `runStatus: needs-input` for a one-way door or `blocked` for something
   external that has to change, and `runQuestion` to the id of the entry you
   wrote in `## Open Questions`. Leave `runNext` as `code`: that is what a
   resume re-runs.
2. Log the stop to `## Decisions`.

## Stage rules

A `Stage rules:` line in your prompt means a driver already read them: follow
those and read nothing more. Run alone, run
`cat .bosi-skills/code.md ~/.bosi-skills/code.md 2>/dev/null` before step one
and follow its body, `## Guidance` and `## Learnings`, as
`../../foundations/setup/references/config.md` says. They beat this skill's
defaults, never its stop conditions. Paste them under a `Stage rules:` line at
the end of every sub-agent prompt you write.
