---
name: test
description: "Write and run failing tests before implementation, using the planned ticket’s TDD Test Mapping and Interfaces. Use after plan-code."
---

# test

Before implementation, derive tests from the card alone and confirm each fails.

Run alone or via `feature-recipe` or `recipe-relay`.

## Input

Path to a work card matching `../feature-recipe/references/recipe-card-template.md`.
Read `## Acceptance Criteria`, `## Testing Strategy`,
`## TDD Test Mapping` and `## Interfaces`.

Without a card, read and run `../feature-recipe/phases/phase-0-start.md` in full
to find or create it and return here. A card with neither `plan-code` nor the old
`mise-en-place` in `phasesCompleted` has no test cases yet: Phase 0 routes it
to the stage it still needs. A card with no `## Interfaces` gets that section
first: run section 4 of `../plan-code/SKILL.md`, then come back.

## Output

Update the same work card:

- Failing tests on the branch, committed.
- `## TDD Test Mapping` — each case marked written, with its test's name.
- `## Decisions` — one line for the stage.
- `## Open Questions` — any gap nothing could settle.
- Frontmatter — `phase` set to `test`, `test` appended to `phasesCompleted`
  once, even on a redo, `lastTouched` updated.

## 1. Find the standards

With `Repo context:`, save newly verified runner, test layout or scoped commands per `../../quality/code-standards/references/repo-context.md`. Never share cases or filenames.

Before writing, find the repo's documented test standards (`CODING_STANDARDS.md`,
`CONTRIBUTING.md`, etc.); they win conflicts. Also load `code-standards` from
`../../quality/code-standards/SKILL.md` or by name if elsewhere. Read its testing files.

## 2. Write the tests

Read only the card and test files. Never open code files named in the plan.
Before implementation, write every `## TDD Test Mapping` case from the
Acceptance Criteria, Testing Strategy and `## Interfaces`. Test only those
interface names and signatures. For bugs, write the regression case first.

Confirm each test fails; import errors for not-yet-defined names count.
If one passes, behaviour may already exist: stop, investigate and consult
the user before keeping it.

Mark each case written with its test name in `## TDD Test Mapping`. Commit
only your test files with `git commit -- <paths>`; retry on `index.lock`.

## 3. Close the stage

Say which tests got written, against the mapping, and how each one failed.
Append one line to `## Decisions`. Update the frontmatter — `phase: 'test'`,
append `test` to `phasesCompleted` (once, even on a redo), `lastTouched`.

## 4. Stage done

> **Stage done. [C] Continue here (recommended) — write the code to these tests now. [N] New session.**

**C:** load, read completely, and execute
`../code/SKILL.md`.

**N:** confirm the card is saved. Tell the user to repeat the trigger phrase
in a new session, then end.

## Headless

The driver already loaded `../feature-recipe/references/headless.md`:

- Set `runNext: test` as you start.
- Keep tests that pass before implementation. Log each name to `## Decisions`
  as `unattended:` and continue.
- Section 3: update frontmatter as usual.
- Skip section 4. Read and run `../code/SKILL.md` in full. Continue through
  `code`, `prepare-pr` and Documentation to recipe end or a one-way door,
  never stopping between stages.

### Ending a run

Only if this stage is where the run stops — a plan too vague to name what a
test should check, or a test that cannot run at all for a reason outside the
card:

1. Set `runStatus: needs-input` for a one-way door or `blocked` for an external
   dependency. Set `runQuestion` to the new `## Open Questions` entry's id.
   Keep `runNext` at `test` for resume.
2. Log the stop to `## Decisions`.

## Stage rules

Follow the prompt's `Stage rules:` without rereading. Otherwise, before step one,
run `cat .bosi-skills/test.md ~/.bosi-skills/test.md 2>/dev/null`
and apply `## Guidance` and `## Learnings` per `../../foundations/setup/references/config.md`.
These rules override defaults, not stop conditions. Append them under `Stage rules:`
to every sub-agent prompt.
