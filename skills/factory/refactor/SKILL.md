---
name: refactor
description: Make the code a code stage just wrote easier to read, easier to understand and cleaner, without changing what it does and without ever touching a test — read the house and repo standards, refactor in small steps with the tests green after each one, keep every name in the card's Interfaces, then rerun the scoped tests, lint and type-check. Required after every stage that writes code (code, review-fix); a line without it fails validation. Runs alone on a work card, or with no card finds or makes one. Use when someone wants the code a stage wrote cleaned up, or this stage redone on a card.
---

# refactor

The step after every stage that writes code. `code` makes the tests pass;
`review-fix` fixes review findings. Neither stops to tidy what it wrote. This
stage does, and only that. Its goal is code that is easier to read, easier to
understand and cleaner. The behaviour the tests pin stays the same, and the
tests stay exactly as they are: this stage never touches a test file.

It is required. `validate-line.py` rejects a line where `code` or `review-fix`
is not followed by `refactor`, or by another stage that writes code and then
`refactor`, and a line cannot drop it. `feature-recipe` runs it after `code`,
`recipe-relay` after its fix and taste unit and after its review and fix, and
it also runs alone.

## Input

The path to a work card, the markdown file that carries a task from one stage
to the next. Its shape is `../feature-recipe/references/recipe-card-template.md`.
The stage reads the card's `## Interfaces`, `## TDD Test Mapping` and
`## Quality Gate Results`.

With no card, load, read completely and execute
`../feature-recipe/phases/phase-0-start.md`. It finds the card for the task or
makes one, then routes back here.

## Output

The same work card, with this stage's parts written:

- Refactor commits on the branch, the mapped tests still passing.
- `## Refactor` — one line per change, or one `none — <reason>` line.
- `## Quality Gate Results` — the checks rerun after the refactor.
- `## Decisions` — one line for the stage.
- `## Open Questions` — only when the stage ends `blocked`.
- Frontmatter — `phase` set to `refactor` and `refactor` appended to
  `phasesCompleted` once, only when `phase` was `code` as the stage started;
  `lastTouched` updated always.

The verdict is `done`, or `blocked` when the tests were red before any change
or a check fails that the stage cannot fix without changing behaviour.

## 1. Find what changed

The stage touches only the code the stage before it wrote. Take the base:

- The card's `refactor-base:` line in `## Refactor`, when a past run of this
  stage left one — the last commit it reviewed.
- Otherwise the merge-base with the default branch.

List the files changed since the base. Keep source files only; test files
are out of reach for this stage, with no exception. Run the tests
`## TDD Test Mapping` maps to those files. When any is red before a single
change, end `blocked`: there is no green to keep.

## 2. Find the standards

Read the repo's own documented standards, a `CODING_STANDARDS.md`,
`CONTRIBUTING.md` or whatever it documents; they win where they conflict.
Load `../../quality/code-standards/SKILL.md` too, and read the files that
govern the kind of code changed. The `## Quality Gate Results` judgement calls
a review logged are candidates here.

## 3. Refactor in small steps

The aim is code that is easier to read, easier to understand and cleaner.
Ask of each piece of changed code: is it easy to read, easy to understand,
clean? Look for what gets in the way: unclear names, long functions, deep
nesting, duplication, dead code, a branch that a lookup would replace,
needless indirection, code that sits in the wrong module, and what the
standards name. A change that does not make the code easier to read or to
understand is not worth making.

Each change keeps behaviour. Never touch a test: do not edit, add, delete,
move or rename a test file, not even to follow a rename. A change that would
need a test to change is out of scope; leave it. Never change a name,
signature or file listed in `## Interfaces`: other work, the tests included,
codes to them. A change the tests do not cover stays out too, since this
stage writes no test to cover it; log it to `## Refactor` as `skipped`.

For each change:

1. Make one change.
2. Run the mapped tests, unchanged. Green: commit only the source paths with
   `git commit -- <paths>` and a message `refactor(<scope>): <what>`. Red:
   revert the change and move on; log it to `## Refactor` as `reverted`. A
   red test is never fixed by changing the test.

Stop when nothing the standards name is left in the changed code, or when the
next change would reach beyond it. Code already clean is a fine result: write
`none — <reason>`.

## 4. Run the checks

Run the project's own checks scoped to the changed files, as `code` does in
its sections 6 to 10 (`../code/SKILL.md`): scoped tests, lint, type-check.
Never fall back to a full-project run; where the project cannot scope, write
it as deferred to CI. Fix what fails in the source without changing
behaviour, or revert the step that broke it. Then confirm no test file
changed since the base: `git diff --name-only <base>` lists none. If one did,
revert it and end `blocked`.

When the card has a `prUrl` and that PR is open, push the commits to its
branch, so the PR carries them.

## 5. Close the stage

Write `## Refactor`, replacing what a past run wrote:

- `refactor-base: <sha>` — the commit this run ends on.
- One line per change: `<file> — <what> — <commit | reverted | skipped>`, or
  one `none — <reason>` line.

Append the rerun checks to `## Quality Gate Results`: what passed and what is
deferred to CI. Append one line to `## Decisions`, prefixed as the driver asks
(`relay:`, `line:`, `unattended:`), or with none when run by a person.

When `phase` was `code` as the stage started, set `phase: 'refactor'` and
append `refactor` to `phasesCompleted` once, even on a redo. Otherwise leave
both: after `review-fix` the PR is already open. Update `lastTouched`. End
`done`, or `blocked` with an entry in `## Open Questions`.

## 6. Stage done

When `phase` was `code` as the stage started:

> **Stage done. [N] New session (recommended) — resume the next stage fresh. [C] Continue here.**

**N:** confirm the card is saved, tell the user to resume with the same
trigger phrase in a new session. End the session.

**C:** load, read completely, and execute `../prepare-pr/SKILL.md`.

Otherwise, report the `## Refactor` lines and stop: the driver that ran this
stage picks the next one.

## Headless

`../feature-recipe/references/headless.md` holds the rules for a headless run.
Read it. In a headless run:

- Set `runNext: refactor` as you start, so a run that dies here can be picked
  up from the card.
- Every choice the stage makes alone is logged to `## Decisions` prefixed
  `unattended:`.
- Section 6 does not apply. When `phase` was `code` as the stage started, load,
  read completely and execute `../prepare-pr/SKILL.md`; the run stops at the
  recipe's end or at a one-way door, never at a stage boundary.

### Ending a run

Only if this stage is where the run stops:

1. Set `runStatus: needs-input` for a question only a person can answer, or
   `blocked` for something external that has to change, and `runQuestion` to
   the id of the entry you wrote in `## Open Questions`. Leave `runNext` as
   `refactor`: that is what a resume reruns.
2. Log the stop to `## Decisions`.

## Stage rules

When this skill's prompt carries a `Stage rules:` line, a driver such as
`assembly-line` or `recipe-relay` already read them: follow those and read
nothing more. Run on its own, read them before step one, as
`../../foundations/setup/references/config.md` says:
`cat .bosi-skills/refactor.md ~/.bosi-skills/refactor.md 2>/dev/null`, the current
folder first, then `$HOME`, and take the body, its `## Guidance` and
`## Learnings`. A rule there beats this skill's default, never a stop
condition, and the current folder's file wins over `$HOME`'s. Paste the rules
under a `Stage rules:` line at the end of every sub-agent prompt this skill
writes. No body means no rules.
