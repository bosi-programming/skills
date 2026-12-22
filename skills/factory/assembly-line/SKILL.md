---
name: assembly-line
description: "Run one or more tickets’ saved assembly lines from comments or files, respecting gates. Use for “run the line” or “assembly line”."
---

# Assembly Line

Orchestrate the ticket's ordered stages here without editing stage files. Workers take checkpoint recommendations. Report one line per stage.

## Input

One or more ticket ids, optionally `--auto` (default) or `--no-auto`. For multiple tickets, follow `./references/queue.md` in input order. Parents with sub-issues belong to `open-restaurant`; under it the caller's flag wins.

Log `line: auto gates on|off` to `## Decisions` once at start; resume with the logged mode.

## Settings

Read the keys below as `../../foundations/setup/references/config.md` says: look them up with `cat .bosi-skills/assembly-line.md ~/.bosi-skills/assembly-line.md 2>/dev/null`, the current folder first, then `$HOME`, then the default.

Empty models keep this session's model. Empty tracker states skip the move.

- `assembly-line.codingModel` (`''`): test and code writers, fix agent.
- `assembly-line.routineModel` (`''`): `prepare-pr`, `code-docs`, review sub-agent.
- `assembly-line.uiReviewerModel` (`''`): UI reviewer.
- `assembly-line.defaultModel` (`''`): other stage agents, including together groups without dedicated keys.
- `assembly-line.startState` (`In Progress`): on taking the ticket.
- `assembly-line.reviewState` (`In Review`): on PR opening.
- `assembly-line.doneState` (`Done`): after `merge` merges.
- `assembly-line.runLog` (`~/.bosi-skills/runs.jsonl`): run log.
- `assembly-line.lineFile` (`{cardsDir}/{ticket}.line.json`): relative to project root. Substitute `feature-recipe.cardsDir` for `{cardsDir}` and ticket id for `{ticket}`.
- `assembly-line.lineDestination` (`ticket`): `plan-assembly-line` saves to `ticket` or `file`; always check both.
- `assembly-line.delivery` (`pr`): `pr` runs `prepare-pr` and `merge` as stages; `main` runs both here per _Straight to main_.
- `feature-recipe.cardsDir` (`./recipes`): line board cards. Use `cat .bosi-skills/feature-recipe.md ~/.bosi-skills/feature-recipe.md 2>/dev/null`.

Project rules are the body of `.bosi-skills/assembly-line.md` (`## Guidance`, `## Learnings`), else of `.bosi-skills/recipe-relay.md`. Paste them word for word under a `Project rules:` line at the end of every sub-agent prompt, before any `Stage rules:`. They beat a stage's default, never a stop condition in section 6.

## 1. Read the line

Before creating a card, read `assembly-line.lineFile` (expand `{cardsDir}` and `{ticket}`), falling back to the latest ticket comment with JSON `"format"` `assembly-line/1`. See `./references/line-format.md`.

Stop without writing and point to `plan-assembly-line` for a missing line, mismatched `ticket` or `{"group": "sub-issues"}` (`open-restaurant` only; check `from` after expansion).

Write the line's JSON to `{scratch}/line.json` and validate it before any stage runs. `$SKILL_DIR` is this skill's folder.

```bash
python3 "$SKILL_DIR/scripts/validate-line.py" {scratch}/line.json --compact
```

When `$SKILL_DIR/scripts/validate-line.py` returns `"valid"` false, stop, write nothing, name each error's `stage` and `rule` (or the missing stage), and point to `plan-assembly-line`. For a line with `from`, use the validator's expanded `"line"` from here on and check the `{"group": "sub-issues"}` stop on it.

Set `kind` once from the ticket body: `## Bug report` is `Bug`; `## Why this shape` or `## Removes` is `Enablement`; `## Design deliverable` is `Design`; `## Before → after` is `Feature`; none is `null`.

## 2. Find or make the card

Follow `../feature-recipe/phases/phase-0-start.md` in this session only until it has a card, as an interactive invocation: take the task from what the user said, don't write `runMode`, ignore its routing. Log the line comment's link, or the line file's path, to `## Decisions` as `line:`.

Before the first stage, take the ticket in its source tracker. Skip on resume if `line: started` exists:

- Move the task to `assembly-line.startState` unless empty or already there or later.
- Assign the runner (`me` in Linear) only if unassigned.
- Log `line: started <state>, assigned <person>` to `## Decisions`, including skips or failures and reasons. Continue on failure.

## 3. Run each stage

Use a fresh private scratch directory outside checkouts per ticket and session. Pass `Repo context: <absolute dir>` to `plan-code`, `test`, `code`, `refactor` and `review-fix` (groups, parallel writers and reruns included). Instruct each worker once, substituting the absolute path of `../../quality/code-standards/scripts/repo_context.py`:

> From each affected package root run `python3 <script> <dir>` before discovery and after config edits. Use `facts` as hints and `verified` as shared conventions, never as check results or commands to run blindly. Discover gaps normally.

A step is one top-level item of the line: a stage name, a stage object (its `with` keys go into the prompt), a parallel group or a together group. Run steps one at a time.

Before spawning for `refactor`, `follow-ups`, `code-docs` or `merge`, even in a together group, follow `./references/preflight.md`. An inline stage runs here under the same rules (including gates), **instead of** the sub-agent below. Count and log it normally; omit `--tokens` when no worker ran. For a partially inline group, log the worker total only on its last stage.

Otherwise each stage runs in its own `general-purpose` sub-agent with the _Stage prompt_ below. `judge`, `ui-review`, `security-review` and `review-fix` run in this session instead, since they spawn their own sub-agents; hand each their own `Stage rules:` to paste into every sub-agent prompt they write.

Use the models in Settings. Give `review-fix` `assembly-line.codingModel` and `assembly-line.routineModel` instead of `recipe-relay` keys; give `ui-review` `assembly-line.uiReviewerModel`. For together groups use the first nonempty: `codingModel` if including `code` or `test`, `defaultModel` if any stage lacks a dedicated key, then `routineModel`.

**One review per delivery.** When the remaining expanded line schedules `prepare-pr` followed by `review-fix` for this change, add `Review owner: review-fix` to every finishing `code` prompt, including sequential `small-fix`, together groups and parallel fix-and-taste. Skip `code`'s section 5 only; keep all scoped checks and signals. Tell `prepare-pr` to skip its own review step and skip its section 5 because the driver handles CI after review. Without that scheduled review, keep `code`'s review and `prepare-pr`'s own review and CI; do not use the checks-only shortcut.

`prepare-pr` opens the PR ready for review, never as a draft, whatever its own draft rules say. Then move the task to `assembly-line.reviewState` in the tracker the card came from.

A `{"parallel": ["test", "code"]}` group follows _Cooking in parallel_. Any other parallel group starts every branch at once and ends when all end.

For `{"together": [...]}`, run stages sequentially in one worker. Keep these dispatch rules:

- Send _Stage prompt_, `Auto gates: on` if enabled, and `Project rules:` once. Under each `Stage <n>: <stage>` give only its `with` keys, overrides, `Stage rules:` and `Next stage:` (last points outside the group). Scope rules to that member.
- Load each skill only when reached, after any applicable preflight. Keep `runNext` there. Finish its closing section before advancing. Stop on the first failing verdict, `needs-input`, `blocked` or `gate`.
- End with one `Verdict <stage>: <verdict>` per stage run. Handle each separately (section 4 for failures, _Gates_ for gates).
- Resume or go back at the named member. Never replay completed PRs or review requests to resume a gate.
- With `assembly-line.delivery` set to `main`, run grouped `prepare-pr` or `merge` only here after predecessors succeed, per _Straight to main_.

Never start planning after `not-reproduced`, open a PR after a failed `a11y-check`, or advance to `merge` after a failed `review-request`. Grouping changes neither `reproduce`'s read-only attempt nor the driver's exclusive authority to merge.

### Stage prompt

> Run the stage's `SKILL.md` on `{card path}` with any `with` keys. Take each `## Headless` checkpoint recommendation and log it to `## Decisions` as `line:`. Never write a `line: step` or a `line: return` line; the driver does that.
>
> Never read the whole card. Read frontmatter and only sections you use or update via `python3 "$SKILL_DIR/scripts/card.py" read {card path} "<section>" ...`. Replace whole-card `Write` with `card.py write` per section, `card.py append` for `## Decisions` and `card.py set` for frontmatter. Keep each decision to one sentence under 200 characters; details belong in the stage's section. Record each finding once: verdict and failing findings in the review stage's section, others only in `## Quality Gate Results`.
>
> Don't read `../feature-recipe/references/headless.md` or set `runMode`. Return after writing the stage's closing section. Never merge, delete intentional work, force-push, rewrite history, run irreversible migrations or change credentials or production. For these or questions without reasonable defaults, stop. Record id, question, options and recommendation in `## Open Questions`. Set `runStatus` to `needs-input` for one-way doors or `blocked` for external dependencies, `runQuestion` to the id. Preserve `runNext`, `phase` and `phasesCompleted`. Log the stop to `## Decisions`. Return at most 100 words on decisions, ending with `Verdict:` and the stage verdict. Keep details on the card.

Replace `$SKILL_DIR` with this skill's absolute folder. Append separate lines in order:

1. Include `Auto gates: on` only when enabled. Tell the worker to take the recommendation per `## Auto gates` with that line, never to approve for a person without it.
2. `Next stage: <stage>` unless last: name the next stage (parallel names joined by `, `; first member for together). This leaves `status` and `runStatus` for the final stage when running `code-docs`.
3. `Project rules:` per Settings.
4. `Stage rules:` after `Project rules:`. Before each stage read `.bosi-skills/<stage>.md` via `cat .bosi-skills/<stage>.md ~/.bosi-skills/<stage>.md 2>/dev/null` and paste the body verbatim. In _Cooking in parallel_ give the test writer `test` rules and the code writer and fix agent `code` rules. Priority: section 6 stops, project rules, stage rules, defaults.

### Cooking in parallel

For this pair only, follow `./references/parallel.md` from writer setup through proof of red and the finishing `code`, including on resume.

### UI review

If `ui-review` is scheduled, follow `./references/ui-review.md` before prompting the last preceding `code` or resuming at `ui-review`.

### Review and fix

After `prepare-pr` returns with a PR open, dispatch the scheduled `review-fix` step once, not an extra call on PR creation. Use normal line order and section 5 bookkeeping, regardless of `status` or `runStatus` except `blocked` or `needs-input`. Never suppress an explicit repeat or a go-back (including `threads-open`), even at the same SHA: new feedback needs a fresh review.

Load, read completely and execute `../../quality/review-fix/SKILL.md` on the card in this session, handing it the project rules, `assembly-line.codingModel` for its fix sub-agent and `assembly-line.routineModel` for its review sub-agent.

Then this session waits for CI once, as `prepare-pr`'s section 5 says (`../prepare-pr/SKILL.md`). Green goes on with no sub-agent. Only a red run starts one sub-agent on `assembly-line.codingModel` that fixes it, without asking and promoting nothing. The next step starts once CI is green or the fix needs a person.

### Straight to main

Only for `assembly-line.delivery: main`, follow `./references/straight-to-main.md` instead of the PR path at `prepare-pr`, `review-fix` and `merge`. Never force-push. A rejected push blocks; missing or red CI stops at the gate.

### Gates

With auto gates on, follow _Auto gates_. With them off, a `gate: human` stage in the catalog (`merge`, `research`, `design-gate`) runs to its gate in a sub-agent, which stops at `runStatus: gate`; write the question to `## Open Questions`, post it in chat, and stop. On approval, the gate stage resumes in this session: `merge` uses `assembly-line.doneState` in place of `open-restaurant.doneState`; `research` gets verdict `approved` and the line ends; `design-gate` gets `approved` and the line goes on. A request for changes resumes it with verdict `changes`, and the line goes back to the latest `plan-code`.

When a run resumes after a gate or a `needs-input` stop, log the person's answer word for word as `line: gate answer <stage>: <answer>` to `## Decisions` before the stage resumes.

### Auto gates

Each gate takes its own recommendation and the line goes on; under `open-restaurant` the caller's choice wins. Log each as `line: auto-gate: <stage> <gate> took <choice>`.

- `design-gate`, `research` and `qa` run in their sub-agent, told `Auto gates: on`, and return a verdict, never `runStatus: gate`: `design-gate` `approved` goes on, `research` `approved` ends the line, `qa` takes its `qa1` recommendation.
- `merge` runs to its gate in a sub-agent told `Auto gates: on` (the stage prompt forbids merging). When its `## Auto gates` section clears the PRs, run the merge in this session with `assembly-line.doneState` in place of `open-restaurant.doneState`; otherwise stop at the gate.
- A failed merge stops at the gate, with the merged, failed and pending lists. Never retry it.
- An unfinished park in `open-restaurant`, `blocked` and `needs-input` still stop the run.

## 4. Go back on a failing verdict

For a verdict matching the stage's `return` in `./references/catalog.json`, stop forward progress and follow `./references/go-back.md` before any retry. Otherwise log the verdict and continue under the usual gates and stops.

## 5. Move to the next stage

Keep `runNext` on the active stage for Phase 0. This session is the only writer of `line: step` and `line: return` lines. Append one `line: step` line per step to `## Decisions` after it returns (including reruns), never again on stop reports: `line: step <n>/<total> <stage> <verdict>`.

Before advancing, write the current line to `{scratch}/line.json` (preserve `from` as is). In one Bash call per step append the run log below, then apply signals (`run-log.py ...; apply-signals.py ...`): `python3 "$SKILL_DIR/scripts/apply-signals.py" <card> {scratch}/line.json --done <steps run> --quiet`. Set `--done` to the number of steps run. Add `--auto-gates` when enabled to avoid redundant human gates.

`$SKILL_DIR/scripts/apply-signals.py` matches `## Signals` against `./references/signals.json` for pending steps only. Matching rows authorize changes; ask no approval. With `--quiet`, `{"changed":false}` keeps the line. Always read warnings and rejections; missing lists are empty.

- Per `"applied"` entry post a ticket comment: `## Assembly line`, one sentence naming signal, raising stage, evidence and stage added/removed, then changed JSON in `stages` form. For file lines rewrite the file in `stages` form instead. Log each `line: signal` to `## Decisions`: `line: signal <signal> <raisedBy> -> <change> <stage> (<comment link>)` (file path instead of link if applicable). Continue from the report's `"line"`.
- Per `"rejected"` entry log `line: signal <signal> <raisedBy> rejected: <stage> <rule>` per error and keep the line.

Tell the user in one line per stage what it produced and what starts next. Advance immediately regardless of stage menu. On resume use the file if present, else latest line comment.

### Run log

Note `startedAt` and `endedAt` around each stage with `date -u +%Y-%m-%dT%H:%M:%SZ`. After every stage run (go-back reruns and parallel branches included), before applying signals, append one line with `$SKILL_DIR/scripts/run-log.py` to `assembly-line.runLog`.

```bash
python3 "$SKILL_DIR/scripts/run-log.py" append --log <assembly-line.runLog> --ticket <id> --kind <kind> --line <from> --stage <stage> --started-at <iso> --ended-at <iso> --verdict <verdict> --loops <n> --tokens <n> --changed-by <signal> --quiet
```

Keep `--quiet` (errors only). Omit `null` and default values:

- `--log`: `assembly-line.runLog`; `--kind`: section 1's `kind`; `--line`: `from` name or `null` for `stages`.
- `--loops` (`loops`): previous runs of this stage. `--changed-by` (`changedBy`): `"applied"` add signal for it.
- `--tokens` (`tokens`): worker harness total; omit for in-session `judge`, `ui-review`, `security-review` and `review-fix`. Together: log each stage run with group times; put total only on the last stage.
- `--verdict`: `Verdict:` or, if stopped without one, `runStatus`.

On failure log `line: run-log failed <stage>: <error>` and continue.

### Line board

Only in a multi-ticket run, follow _Line board_ in `./references/queue.md` at each ticket stop.

## 6. Stop conditions

Stop only at the line's end (`runStatus: terminal`), at a gate (`runStatus: gate`) that auto gates did not take, or when a stage reports `blocked` or `needs-input` in `runStatus`; never merely because a stage finished. On a stop, report the open question to the user directly in this chat, after section 7 and section 8. Running this skill again on the same ticket resumes at the step after the last `line: step` line. In a queue, a stop ends that ticket's run, not the queue.

## 7. Close down

While the run goes on, handle a stalled stage as `./references/stalls.md` says, with the prefix `line:`.

At every stop, before the chat report, end every sub-agent and background shell this line started (`TaskStop` in Claude Code), dev servers for screenshots included, and any process on a port or pid it noted; leave alone what it did not start. Log `line: closed down <n> agents, <n> shells` to `## Decisions`, naming anything that would not stop, and put it in the report.

## 8. Learnings

After section 7, read `## Decisions` from after the last `line: learnings checked` line, or from the top when there is none, for:

- each `line: return` line: a stage that went back, and why;
- each `line: gate answer` line: a person who corrected or redirected a stage;
- a stage that stopped `blocked` or `needs-input` for a reason a rule would have prevented.

A learning is a rule that would have prevented one. Write each to `## Learnings` of the `.bosi-skills/` file of the skill it changes, as `## Writing a learning` in `../../foundations/setup/references/config.md` says, log `line: learning <file> <rule>` and name it in the report. Then log `line: learnings checked`, even when nothing was written. In a queue, run this per ticket.

End with one **Next for the factory** line: the learning or skill fix that would have saved most this run, or `none`.
