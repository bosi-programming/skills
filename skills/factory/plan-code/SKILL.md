---
name: plan-code
description: "Design a ticket’s solution before coding. Plan implementation, interfaces, acceptance criteria, config changes and test cases on the work card."
---

# plan-code

Get everything ready before the code gets written: the design, the tests that
prove it, and the names both test and code are written to.

Run alone or via `feature-recipe` or `recipe-relay`.

## Input

Path to a work card matching `../feature-recipe/references/recipe-card-template.md`.

Without a card, read and run `../feature-recipe/phases/phase-0-start.md` in full
to find or create it and return here. A card with an empty `## Problem` has not
been through `evaluate-ticket`: Phase 0 routes it there first.

## Output

Update the same work card:

- `## Solution` — the approach, with any config changes.
- `## Implementation Plan` — the steps.
- `## Acceptance Criteria` — testable, with the edge cases.
- `## Testing Strategy` — what gets tested and how.
- `## TDD Test Mapping` — the test cases, each marked not yet written.
- `## Interfaces` — the public names both writers code to.
- `## Signals` — `schema-change — plan-code — <plan line>` when the plan
  changes a database schema, a migration or a public contract.
- `## Decisions` — one line for the stage.
- `## Open Questions` — any gap nothing could settle.
- Frontmatter — `phase` set to `plan-code`, `plan-code` appended to
  `phasesCompleted` once, `lastTouched` updated.

## 1. Draft the design, section by section

With `Repo context:`, use only the package and config locations. Leave test-framework discovery to `test`.

Read the `## Problem` section of the work card, then draft all five
sections below in one pass — don't stop between them for approval. Present
the whole design as one document and take one round of feedback; go back
only to the sections the user actually flags, not the whole set. Write the
approved version to the work card.

- **Solution** — the overall approach, the key design decisions, how it fits
  the existing system.
- **Implementation Plan** — the concrete steps: files/modules to touch, the
  order, the integration points.
- **Acceptance Criteria** — specific, testable, covering the happy path and
  the edge cases from `## Problem`.
- **Testing Strategy** — what gets tested and how, mapped to each acceptance
  criterion.
- **Config changes** — anything to add, change, or remove; write "none
  required" if there's nothing here rather than leaving it blank.

## 2. Cross-check the card

Once every section above is drafted, ask one closing question rather than
running `grill-me` over the design: does the Implementation Plan cover every
Acceptance Criterion, and does the Testing Strategy map to both? The
section-by-section drafting in step 1 already caught most gaps as they were
written — this is a single check, not another full-tree interrogation. Get
the user's answer, fix what it turns up, and move on.

## 3. List the test cases

This is where test cases get decided, not written — `test` is where they
get written, and `code` makes them pass. No code, no test-framework exploration here;
that happens in `test`, right before the real tests get written.

1. Work through the acceptance criteria one at a time. For each, list the
   test case(s) covering its happy path and the edge cases the Testing
   Strategy calls for — a short name and a one-line description per case.
2. If the task is a bug fix, list the regression case first (it proves the
   bug is real) before the cases defining the fix.
3. Present the full case list to the user, iterate until approved.

Write the approved AC → test-case list to the `## TDD Test Mapping` section,
each case marked not yet written.

## 4. Write the interfaces

Read the card's Solution, Implementation Plan and `## TDD Test Mapping`, then
write the `## Interfaces` section. For each repo the plan touches, list the
public names, their signatures or shapes, and the files they live in. Make it
precise enough that a test writer and a code writer can each code to it
alone, without seeing the other's work.

A plan too vague to name them stops the stage: write the gap to
`## Open Questions` and set `runStatus: needs-input`.

## 5. Close the stage

When a step of `## Implementation Plan` changes a database schema, a
migration or a public contract, write
`schema-change — plan-code — <plan line>` to `## Signals`, quoting the plan
line that names it. `assembly-line` then adds `design-gate` after this stage,
so a person reads the plan before any code. No plan line to quote means no
signal.

Append one line to `## Decisions`. Update the frontmatter —
`phase: 'plan-code'`, append `plan-code` to `phasesCompleted` (once, even on a
redo), `lastTouched`.

## 6. Stage done

> **Stage done. [N] New session (recommended) — resume the next stage fresh. [C] Continue here.**

**N:** confirm the card is saved. Tell the user to repeat the trigger phrase
in a new session, then end.

**C:** load, read completely, and execute
`../test/SKILL.md`.

## Headless

The driver already loaded `../feature-recipe/references/headless.md`:

- Set `runNext: plan-code` as you start.
- Write directly to the card without approval. Log decisions in `## Decisions`.
- Section 1: use your best design judgement, never placeholders. Log each as `unattended:`.
- Section 2: cross-check yourself. Fix and log any gaps or log "no gap found."
- Section 3: write `## TDD Test Mapping`; log case counts per acceptance criterion.
- Section 4: write `## Interfaces`; log it `unattended:`.
- Section 5: update frontmatter as usual.
- Skip section 6. Read and run `../test/SKILL.md` in full.
  Continue through `test`, `code`, `prepare-pr` and Documentation to recipe end
  or a one-way door, never stopping between stages.

### Ending a run

Only if this stage is where the run stops — a design decision with no
reasonable default: the ticket leaves the approach genuinely ambiguous, a
prerequisite fact no tool in this session can find, or a plan too vague for
section 4 to name its interfaces.

1. Set `runStatus: blocked` (or `runStatus: needs-input` for the section 4
   stop) and `runQuestion` to the id of the entry you wrote in
   `## Open Questions`.
   Keep `runNext` at `plan-code` for resume.
2. Log the stop to `## Decisions`.

## Stage rules

Follow the prompt's `Stage rules:` without rereading. Otherwise, before step one,
run `cat .bosi-skills/plan-code.md ~/.bosi-skills/plan-code.md 2>/dev/null`
and apply `## Guidance` and `## Learnings` per `../../foundations/setup/references/config.md`.
These rules override defaults, not stop conditions. Append them under `Stage rules:`
to every sub-agent prompt.
