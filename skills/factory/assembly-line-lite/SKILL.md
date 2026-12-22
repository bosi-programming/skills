---
name: assembly-line-lite
description: "Run saved ticket lines in one session without other skills or sub-agents. Use for “assembly-line-lite” or “run the line lite”."
---

# Assembly Line Lite

Do the work here. Never load or invoke other skills, spawn sub-agents or switch models.
Keep notes in context, not cards or run logs. Reuse evidence until its inputs change.

## Load once

For `assembly-line` and `feature-recipe`, use `cat .bosi-skills/<group>.md ~/.bosi-skills/<group>.md 2>/dev/null`.
Per `../../foundations/setup/references/config.md`, project settings and guidance precede home, then defaults:

- `feature-recipe.cardsDir` (`./recipes`), `assembly-line.lineFile` (`{cardsDir}/{ticket}.line.json`), `assembly-line.delivery` (`pr`).
- `assembly-line.startState` (`In Progress`), `assembly-line.reviewState` (`In Review`), `assembly-line.doneState` (`Done`). Skip empty states.

Process tickets in order. Read the ticket and expand `{cardsDir}` and `{ticket}` in the local line path.
Only if the file is absent, save the latest `assembly-line/1` comment's JSON to a temporary file.
Validate before changes. `$SKILL_DIR` is this skill's folder; `$LINE` is the JSON file.

```bash
python3 "$SKILL_DIR/../assembly-line/scripts/validate-line.py" "$LINE" --compact
```

Use the returned `line` if expanded, otherwise the input. Stop this ticket on missing/invalid JSON or ticket mismatch.
Report validation errors by stage and rule. Stop before any stage on `group: sub-issues`.

## Run

- Move to startState without moving backwards. Run the scheduled stages below in line order, honoring `with` inputs.
- Flatten `together` and `parallel` in order, tests first. Use consecutive `code` steps to implement once, then verify.
- Adjust pending stages in memory: add missing `design-gate` for schema, migration or public contract changes before coding.
- After coding, add missing `security-review` for auth, permissions, secrets, external input, crypto or dependency changes.
- Skip `ui-review` and `a11y-check` only when the diff cannot affect a screen.
- On failure, use only that stage's `return` in `../assembly-line/references/catalog.json`. Retry from the latest target within its limit.
- Stop on missing evidence, blockers, exhausted retries or irreversible decisions. Never force-push, discard work or change production or credentials.
- At design, research and merge gates, `--auto` (default) takes the recommendation only when all prerequisites pass.
- `--no-auto` asks and waits at each gate. Never bypass required reviews or checks.
- Resume at the paused stage without duplicating posts or PRs. Report results, evidence and any blocker once per ticket.

After delivery starts, commit and push any further verified edits to the same branch before checking final CI.
With `delivery: main`, push to the default branch instead of opening a PR, review the pushed range,
and verify green CI on the final commit instead of merging. Stop on rejected push or failed merge.

## Stages

- `judge` — Check scope, acceptance criteria and dependencies. Stop on gaps.
- `contract` — Extract shared types into contract.json; flag missing definitions.
- `reproduce` — Confirm the bug on the default branch without edits. Stop if not reproduced.
- `evaluate-ticket` — State the problem, goal and measurable acceptance criteria.
- `research` — Answer each question with sources, post findings and gate. Approval ends the line.
- `plan-code` — Map criteria to files, interfaces, changes and tests.
- `design-gate` — Present the plan and contract changes for approval before implementation.
- `test` — Write focused tests and confirm they fail for the expected reason.
- `code` — Implement the smallest fix. Run scoped tests, lint and type checks.
- `refactor` — Simplify changed code without changing behavior or tests. Rerun affected checks.
- `ui-review` — Compare changed screens against the design; flag visual regressions.
- `a11y-check` — Check changed screens with axe, keyboard navigation, focus and contrast.
- `security-review` — Review changed trust boundaries and protections. Fail on high or critical findings.
- `prepare-pr` — Commit scoped changes, push, open or reuse a ready PR and move to reviewState.
- `review-fix` — Review diff and feedback against criteria. Fix verified issues test-first, push and check CI.
- `code-docs` — Update relevant docs and summarize delivery without closing a pending ticket.
- `follow-ups` — Fix remaining in-scope findings on the same PR; explain skips. Open no tickets.
- `integrate` — Combine branches locally in dependency order for QA. Never push the integration branch.
- `qa` — Exercise each criterion on the integrated change. Record verdicts and evidence.
- `proof` — Post criteria, verdicts and evidence on relevant PRs and ticket.
- `review-request` — Check CI, request reviewers and notify the team. Stop if skipped.
- `merge` — Check CI is green, required approvals present, threads resolved and no changes requested. Gate, merge once, then move to doneState.
