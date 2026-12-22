---
name: merge
description: "Check PRs for open threads and merge in dependency order. Ask for human approval unless auto gates are on."
---

# merge

The last human gate on every line. Run alone or on a line, including parent lines via `open-restaurant` and `assembly-line`. This skill never merges without a
person approving at the gate, unless auto gates are on: see _Auto gates_. Prefix each log line `restaurant:` under
`open-restaurant`, `unattended:` in a headless run, `merge:` when run alone.

## Input

Provide a card path. Work card format:
`../feature-recipe/references/recipe-card-template.md`. Its `task` names the
ticket, and its PRs are `prUrl` and every PR under `## PR`, in that order. Service card (`../open-restaurant/SKILL.md`): `parent` names
a parent issue, and its PRs are the PR column of `## Sub-issues`, ordered by
`blocked by`, with `base` naming a stacked PR's base.

Parent mode when the card is a service card. One-ticket mode on a work card. A
PR already merged counts as merged, so a resume skips it.

With no card, no PR, or a PR closed without merging, stop, write nothing else,
set `runStatus: blocked`, and log it. The stage never ran, so there is no
verdict.

## Output

Update the same card:

- `## Merge` — the merged, failed and pending lists, and any open threads; made
  on a work card when missing.
- `## Decisions` — the verdict line.
- `runStatus` — `gate` at the gate, `terminal` on `merged`, `needs-input` on
  `threads-open`, `blocked` on bad input.
- `gate` — `merge`, only where the card has the field.
- `lastTouched`.

The tracker gets the moves and comment of section 4. The verdict is `merged` or
`threads-open`. The stage leaves `phase`, `phasesCompleted` and `status` as they
are.

## Settings

Resolve the key and the guidance from the settings folder as
`../../foundations/setup/references/config.md` describes, without opening that file:
`cat .bosi-skills/open-restaurant.md ~/.bosi-skills/open-restaurant.md 2>/dev/null`, current
folder first, then `$HOME`, then the default:

- `open-restaurant.doneState` — the state a merged ticket, and a parent with no
  open criterion, moves to. Default `Done`; `''` means no move.

Guidance comes from the body of `.bosi-skills/open-restaurant.md`, its `## Guidance` and `## Learnings`, and
from the body of `.bosi-skills/merge.md` once that file exists.

## 1. Threads

Use fresh preflight facts from the driver or collect them once per PR. `$SKILL_DIR` is this skill's folder. Add `--auto` only with `Auto gates: on`.

```bash
python3 "$SKILL_DIR/scripts/pr_facts.py" "<pr-url>"
```

Use `state` for the input checks, `threads` below and `passingChecks` and `reviewDecision` for the first two auto tests only. These facts never approve a merge. Refresh after a resume, retarget or head change. On `action: run`, any error or missing evidence, do the original checks directly; never infer approval.

For each PR not yet merged, read its unresolved review threads through `gh`
(GraphQL `reviewThreads`, `isResolved`). On any unresolved thread, list them per
PR in `## Merge`, log the verdict `threads-open` to `## Decisions`, set
`runStatus: needs-input`, update `lastTouched`, and end `threads-open`; the stage
merges nothing. The line returns to `review-fix`, at most twice, then a human
gate.

## 2. Gate

Stop for a human unless auto gates are on: set `runStatus: gate` and `gate: merge` where the
card has the field, write the pending list to `## Merge`, and report the PRs.
For each PR not yet merged, add one line to the report: the file that holds the
core of the change, and what the tests and the proof covered, so the person
starts reading there instead of at the top of the diff. Approval is a person's answer in chat in the session that resumes it; without
it the stage stays at the gate. On approval, go on to section 3.

## 3. Merge

Merge in blocks order. A ticket's PRs come one after another; a stacked PR gets
its retarget to the default branch once its blocker merges, and merges after it.
A failed merge stops at the gate again, with the merged, failed and pending
lists in `## Merge`. On approval, resume from the failed one. Merge with
`gh pr merge`; never `--admin`, never force-push.

## 4. Done

After the last merge, move every merged ticket (the work card's `task`, or each
merged sub-issue) to `open-restaurant.doneState` unless it is empty. In parent
mode, move the parent there only if proof leaves no criterion open; else comment
`## Open criteria <parent>` listing each one. Set `runStatus: terminal`, log
verdict `merged` to `## Decisions`, update `lastTouched`, and end `merged`.

## Auto gates

Enable only with the exact prompt line `Auto gates: on`. With no
such line it is off, and sections 2 and 3 run as written.

When on, section 2 takes the recommendation instead of stopping. It approves
when every PR not yet merged passes all three tests below, and the fourth
when the line ran a `proof` stage:

- `gh pr checks` on each PR shows every check passing, none pending or failing;
- `gh pr view <pr> --json reviewDecision` is not `CHANGES_REQUESTED`;
- section 1 found no unresolved thread;
- when `## Decisions` holds a `step <n>/<total> proof <verdict>` line, from
  `line:` or `restaurant:`: the latest such line reads `done`, and the PR's
  latest `## Proof` comment gives no criterion it owns as `fail`, or as
  `inconclusive` or `not proved` inside QA scope. A manual criterion still
  pending or one out of QA scope does not fail the test.

Log `<prefix> auto-gate: merge gate took approve` to `## Decisions` (an `auto-gate:` line), then go on
to section 3. When any PR fails a test, take no recommendation: stop at the
gate as section 2 says, with the failing PRs and the test each failed in
`## Merge`. Pending or failing checks and a requested change fall back to the
human gate; no new verdict exists.

A failed `gh pr merge` stops at the gate again, with the merged, failed and
pending lists in `## Merge`, and logs `<prefix> auto-gate: merge failed`. The
stage never retries it by itself. It never uses `--admin` and never
force-pushes. Threads still open past the return limit end `needs-input`, as
section 1 says: the recommendation there is `stop`, logged as
`<prefix> auto-gate: merge past limit took stop`.

## Headless

The driver already loaded `../feature-recipe/references/headless.md`:

- Prefix each log line `unattended:`.
- A headless run never approves on a person's behalf, so it always ends at the
  gate, except under _Auto gates_ above.
- It never force-pushes or deletes work.

### Ending a run

At the gate:

1. Set `runStatus: gate`, and `gate: merge` where the card has the field.
2. Leave `runNext`, `phase` and `phasesCompleted` alone.
3. Log the stop to `## Decisions`.

## Stage rules

Follow the prompt's `Stage rules:` without rereading. Otherwise, before step one,
run `cat .bosi-skills/merge.md ~/.bosi-skills/merge.md 2>/dev/null`
and apply `## Guidance` and `## Learnings` per `../../foundations/setup/references/config.md`.
These rules override defaults, not stop conditions. Append them under `Stage rules:`
to every sub-agent prompt.
