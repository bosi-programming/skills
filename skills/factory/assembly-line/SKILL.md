---
name: assembly-line
description: "Run the stages a ticket's line names, from its line comment or line file, each in its own sub-agent that takes its own recommendations: validate the line, go back on a failing verdict, stop at gates. Takes several tickets in turn. Use when the user wants tickets' lines run, or says \"run the line\" or \"assembly line\"."
---

# Assembly Line

Runs a ticket's line, the ordered stages its line comment names, without changing any stage's files. This session orchestrates; each stage runs in a sub-agent that takes every checkpoint's own recommendation, so this chat gets one line per stage.

## Input

One or more ticket ids, and optionally `--auto` or `--no-auto`. Several tickets run one after another, in the order given: read and follow `./references/queue.md`. A parent with sub-issues is the work of `open-restaurant`.

With neither flag, auto gates are on; under `open-restaurant` the caller's flag wins. Log `line: auto gates on|off` to `## Decisions` once at the start; a resume reads the mode from there.

## Settings

Read the keys below as `../../foundations/setup/references/config.md` says: look them up with `cat .bosi-skills/assembly-line.md ~/.bosi-skills/assembly-line.md 2>/dev/null`, the current folder first, then `$HOME`, then the default.

- `assembly-line.codingModel` (`''`): model for the test writers, the code writers and the fix agent.
- `assembly-line.routineModel` (`''`): model for `prepare-pr`, `code-docs` and the review sub-agent.
- `assembly-line.uiReviewerModel` (`''`): model for the UI reviewer.
- `assembly-line.defaultModel` (`''`): model for every other stage sub-agent, and for a together group none of whose stages has its own key.
- `assembly-line.startState` (`In Progress`): tracker state the ticket moves to when the line takes it. Empty skips the move.
- `assembly-line.reviewState` (`In Review`): tracker state once the PR is open. Empty skips the move.
- `assembly-line.doneState` (`Done`): tracker state once `merge` merges. Empty skips the move.
- `assembly-line.runLog` (`~/.bosi-skills/runs.jsonl`): the file the run log goes to.
- `assembly-line.lineFile` (`{cardsDir}/{ticket}.line.json`): the local line file. `{cardsDir}` stands for `feature-recipe.cardsDir` and `{ticket}` for the ticket id; the path is relative to the project root.
- `assembly-line.lineDestination` (`ticket`): where `plan-assembly-line` saves a line, `ticket` or `file`. This skill reads both places whatever it holds.
- `assembly-line.delivery` (`pr`): `pr` runs `prepare-pr` and `merge` as stages; `main` runs them in this session, as _Straight to main_ says.
- `feature-recipe.cardsDir` (`./recipes`): the folder the line board reads cards from; look it up with `cat .bosi-skills/feature-recipe.md ~/.bosi-skills/feature-recipe.md 2>/dev/null`.

An empty model keeps the model this session runs on.

Project rules are the body of `.bosi-skills/assembly-line.md` (`## Guidance`, `## Learnings`), else of `.bosi-skills/recipe-relay.md`. Paste them word for word under a `Project rules:` line at the end of every sub-agent prompt, before any `Stage rules:`. They beat a stage's default, never a stop condition in section 6.

## 1. Read the line

Read the line before any card exists: the line file at `assembly-line.lineFile` (`{cardsDir}` and `{ticket}` filled in), else the ticket's latest line comment, the one whose json block has `"format"` `assembly-line/1`. The file wins when both exist. `./references/line-format.md` says what a line holds.

Stop and write nothing, naming `plan-assembly-line`, when:

- there is no line comment and no line file;
- the line's `ticket` names another ticket;
- the line holds `{"group": "sub-issues"}`, which is `open-restaurant`'s work (a `from` line is checked after validation, below).

Write the line's JSON to `{scratch}/line.json` and validate it before any stage runs. `$SKILL_DIR` is this skill's folder.

```bash
python3 "$SKILL_DIR/scripts/validate-line.py" {scratch}/line.json --compact
```

When `$SKILL_DIR/scripts/validate-line.py` returns `"valid"` false, stop, write nothing, name each error's `stage` and `rule` (or the missing stage), and point to `plan-assembly-line`. For a line with `from`, use the validator's expanded `"line"` from here on and check the `{"group": "sub-issues"}` stop on it.

Set `kind` once from the ticket body: `## Bug report` is `Bug`; `## Why this shape` or `## Removes` is `Enablement`; `## Design deliverable` is `Design`; `## Before → after` is `Feature`; none is `null`.

## 2. Find or make the card

Follow `../feature-recipe/phases/phase-0-start.md` in this session only until it has a card, as an interactive invocation: take the task from what the user said, don't write `runMode`, ignore its routing. Log the line comment's link, or the line file's path, to `## Decisions` as `line:`.

Then take the ticket in the tracker it came from, before any stage runs: move it to `assembly-line.startState` unless that is empty or the ticket already sits in that state or a later one, and assign it to the person running the line (`me` in Linear) when it has no assignee. Leave a ticket assigned to someone else as it is. Log `line: started <state>, assigned <person>` to `## Decisions`, naming each part skipped and why. A failed move or assign is logged the same way, and the run goes on. A resume skips this step when a `line: started` line exists.

## 3. Run each stage

For this ticket run, reserve a fresh private directory outside all checkouts under scratch. Pass `Repo context: <absolute dir>` to `plan-code`, `test`, `code`, `refactor` and `review-fix`, including grouped stages, parallel writers and reruns. Include this instruction once per worker, replacing the script path with the absolute path of `../../quality/code-standards/scripts/repo_context.py`: “From each affected package root, run `python3 <script> <dir>` once before discovery and after config edits. Use `facts` as hints and `verified` for shared conventions, never as check results or commands to execute blindly. Discover gaps normally.” Start fresh for another ticket or session.

A step is one top-level item of the line: a stage name, a stage object (its `with` keys go into the prompt), a parallel group or a together group. Run steps one at a time.

Before spawning for `refactor`, `follow-ups`, `code-docs` or `merge`, even in a together group, follow `./references/preflight.md`. An inline stage runs here under the same rules (including gates), **instead of** the sub-agent below. Count and log it normally; omit `--tokens` when no worker ran. For a partially inline group, log the worker total only on its last stage.

Otherwise each stage runs in its own `general-purpose` sub-agent with the _Stage prompt_ below. `judge`, `ui-review`, `security-review` and `review-fix` run in this session instead, since they spawn their own sub-agents; hand each their own `Stage rules:` to paste into every sub-agent prompt they write.

Models: `assembly-line.codingModel` for writers and the fix agent; `assembly-line.routineModel` for `prepare-pr` and `code-docs`; `assembly-line.defaultModel` for every other stage sub-agent. Hand `codingModel` and `routineModel` to `review-fix` in place of the `recipe-relay` keys, and `assembly-line.uiReviewerModel` to `ui-review`. A together group runs on the first non-empty of `codingModel` (when it holds `code` or `test`), `defaultModel` (when it holds a stage with no key of its own), then `routineModel`.

**One review per delivery.** When the remaining expanded line schedules `prepare-pr` followed by `review-fix` for this change, add `Review owner: review-fix` to every finishing `code` prompt, including sequential `small-fix`, together groups and parallel fix-and-taste. Skip `code`'s section 5 only; keep all scoped checks and signals. Tell `prepare-pr` to skip its own review step and skip its section 5 because the driver handles CI after review. Without that scheduled review, keep `code`'s review and `prepare-pr`'s own review and CI; do not use the checks-only shortcut.

`prepare-pr` opens the PR ready for review, never as a draft, whatever its own draft rules say. Then move the task to `assembly-line.reviewState` in the tracker the card came from.

A `{"parallel": ["test", "code"]}` group follows _Cooking in parallel_. Any other parallel group starts every branch at once and ends when all end.

A `{"together": [...]}` group runs its stages in order in one sub-agent, so the system prompt and settings load once. Send the shared _Stage prompt_, `Auto gates: on` when enabled, and `Project rules:` once. Under each `Stage <n>: <stage>` give just its `with` keys, overrides, `Stage rules:` and `Next stage:` (the last points outside the group). Apply each stage's rules only there. Load its skill only when reached, after preflight; keep `runNext` on that member. Tell it to run each stage to its closing section before starting the next, to stop at the first stage that ends on a failing verdict, `needs-input`, `blocked` or `gate`, and to end its reply with one `Verdict <stage>: <verdict>` line per stage it ran. The driver then treats each stage's verdict as if that stage had run alone: section 4 for a failing verdict, _Gates_ for a gate. A resume or go-back starts at the named member, not the beginning of the group. Never replay a completed PR or review request to resume a gate. When `assembly-line.delivery` is `main`, a grouped `prepare-pr` or `merge` runs only in this session, only after its predecessors succeeded, as _Straight to main_ says.

Never start planning after `not-reproduced`, open a PR after a failed `a11y-check`, or advance to `merge` after a failed `review-request`. Grouping changes neither `reproduce`'s read-only attempt nor the driver's exclusive authority to merge.

### Stage prompt

> Load and execute the stage's `SKILL.md` against the recipe card at `{card path}`, with the stage's `with` keys, if the line gives any. Follow its own `## Headless` section for every checkpoint it names, taking the recommendation it states, and log it to `## Decisions` prefixed `line:` (a person is running this, just not being asked). Never write a `line: step` or a `line: return` line to `## Decisions`: the driver writes them, once per step, after the stage returns.
> When auto gates are on, add the line `Auto gates: on` as its own line at the end of this prompt, before `Project rules:`. With it, a gate stage takes its own recommendation as its `## Auto gates` section says. Without it the stage never approves for a person.
> When a step follows this one, add the line `Next stage: <stage>` as its own line at the end of this prompt, after `Auto gates: on` and before `Project rules:`, naming the next step's stage (a parallel group's stages joined by `, `; a together group's first stage). `code-docs` reads it to leave `status` and `runStatus` to the stage that ends the line. The last step gets no such line.
> Never read the whole card. Read the frontmatter and only the sections the stage reads or writes with `python3 "$SKILL_DIR/scripts/card.py" read {card path} "<section>" ...`, and write each section with `card.py write`, `card.py append` (for `## Decisions`) or `card.py set` (frontmatter), in place of any whole-card `Write` the stage's file asks for. The driver writes this skill's folder, as an absolute path, in place of `$SKILL_DIR` here. Each `## Decisions` line is one sentence under 200 characters; the detail goes in the section the stage owns. A finding goes in one section only: the review stage's own section keeps the verdict and the findings that fail it; the rest go to `## Quality Gate Results` alone.
> Do not read `../feature-recipe/references/headless.md`: this prompt holds what you need from it. Stop and return control once the stage's closing section is written. Do not set `runMode` on the card. Never merge, delete work written on purpose, force-push, rewrite history, run an irreversible migration, or change credentials or production. At one of those, or at a question with no reasonable default, stop: write an entry to `## Open Questions` with an id, the question, the options and your recommendation; set `runStatus` to `needs-input` for a one-way door or `blocked` when something external must change; set `runQuestion` to the id; leave `runNext`, `phase` and `phasesCompleted` alone; and log the stop to `## Decisions`. Return at most 100 words on what got decided, and end the reply with `Verdict:` and the stage's verdict. The rest stays on the card.

Before each stage, read `.bosi-skills/<stage>.md` with `cat .bosi-skills/<stage>.md ~/.bosi-skills/<stage>.md 2>/dev/null` and paste its body word for word under a `Stage rules:` line at the end of the prompt, after `Project rules:`. In _Cooking in parallel_, the test writer gets `test`'s rules; the code writer and the fix agent get `code`'s. A stage rule beats the stage's default, never a stop condition in section 6; a project rule beats a stage rule.

### Cooking in parallel

Tests and code get written at once, by agents that cannot see each other's work. Run these steps every time a `test` and `code` group comes up, even for one repo, each agent on `assembly-line.codingModel`.

1. **Interfaces.** `plan-code`'s section 4 writes `## Interfaces` before either writer starts: per repo, the public names, signatures and files. Both writers code to that section alone. A plan too vague to name them stops the run with `runStatus: needs-input`. A card resumed at Cooking without the section gets one sub-agent that runs that section of `plan-code`.
2. **Writers.** First log each repo's `HEAD` to `## Decisions` as `line: parallel base <repo> <sha>`. For each repo, spawn its test writer and its code writer at once, both on the same branch and worktree: the repo's own checkout, on `{branch}`. Start every pair before waiting on any. Each writer commits only its own files with `git commit -- <paths>`, retrying on `index.lock`.
   - The **test writer** loads `test` (`../test/SKILL.md`) with the stage prompt, limited to its repo. It reads the Acceptance Criteria, Testing Strategy, `## TDD Test Mapping` and `## Interfaces`, and opens no file the code writer touches. It writes the tests and confirms they fail (an import error for a name not yet written counts), commits, and before it returns writes `## TDD Test Mapping` back with each case marked written, so no `Not yet written` stays for a test that exists. A test that already passes stays in, logged to `## Decisions` as `line:` with its name. It stops after `test`'s section 3. Its reply gives one `Test: <path> — <command>` line per test file, the command running that file alone and printing TAP where it can (`node --test --test-reporter=tap <file>`). A test that must hold without the code, such as a regression case on an existing name, goes in a file that does not import the new names.
   - The **code writer** loads `code` (`../code/SKILL.md`) with the stage prompt, limited to its repo, as its _Beside test_ section says. It reads the Solution, Implementation Plan, Config changes and `## Interfaces`, opens no test file, and writes and commits the code without tests, under `code`'s standards and plan-drift rules, minus running the tests.
3. **Prove red.** Once both writers return, prove each new test fails without the code. Per repo, write `{scratch}/<ticket>/prove-red-<repo>.json` with `repo`, `base` (the `line: parallel base` sha), `tests` (`path` and `command` of each `Test:` line) and `exclude` (tracked non-code paths, such as the card), then run `prove-red.py`:

   ```bash
   python3 "$SKILL_DIR/scripts/prove-red.py" "{scratch}/<ticket>/prove-red-<repo>.json" --compact
   ```

   It reports each test file's `verdict` (`red` or `weak`), TAP counts (`red` of `total`, absent without TAP), exit, any timeout and a `weak` list. Log to `## Decisions`:
   - `line: red <path> — <n> of <m> fail without the code`, or `line: red <path> — fails without the code` without TAP.
   - `line: weak <entry> passes without the code` per `weak` entry. A weak test stays in, and nobody tells the fix agent to change it. A file whose import fails counts as one red test, so a weak test hides in a file that imports a new name.
   - Exit 2 touched nothing: log `line: prove red skipped <repo>: <error>` and go on.
   - Exit 1 means a code path still differs from `HEAD`: write an `## Open Questions` entry naming the paths, set `runStatus: blocked`, and stop.
4. **Fix and taste.** First run every `Test:` command at `HEAD` in this session. When all pass and `review-fix` owns the review, the `code` after the group runs checks only: one sub-agent on `assembly-line.routineModel` loads `code` (`../code/SKILL.md`) with the stage prompt plus the line `Checks only: start at section 6`, so it runs the project's checks and section 7 (signals included), and writes no code unless a check fails. Log `line: fix and taste checks only: <n> test files green at <sha>`. Otherwise the `code` after the group is the full fix and taste agent: one sub-agent on `assembly-line.codingModel` loads `code` again with the stage prompt, on `{branch}`. It starts at step 2 of `code`'s section 2: make the red tests pass by fixing the code, not the test, unless the test contradicts `## Interfaces` or the Acceptance Criteria. Then it runs the rest of `code` under _One review per delivery_ above. `code`'s project checks stay its hard gate.

### UI review

Load, read completely and execute `../../quality/ui-review/SKILL.md` on the card in this session, handing it the project rules and the model `assembly-line.uiReviewerModel` names.

Before anything else, check the ticket for a design image (`ui-review`'s section 1). With none, write `## UI Review` as `Verdict: inconclusive — no design image on the ticket`, log it as `line:`, and move on: no `code` takes screenshots and no reviewer starts. A rerun after a go-back does the same in one line.

With a design image, tell the latest `code` before it to screenshot into `{scratch}/ui-review/` once its checks pass: clear the folder, bring the change up the way the project does, screenshot every state the Acceptance Criteria name, then stop what it started. If it cannot, its summary says `none: <reason>`: the verdict is `inconclusive`, no reviewer starts, the reason goes on the card as `line:`, and the run moves on.

### Review and fix

After `prepare-pr` returns with a PR open, dispatch the scheduled `review-fix` step once, not an extra call on PR creation. Use normal line order and section 5 bookkeeping, regardless of `status` or `runStatus` except `blocked` or `needs-input`. Never suppress an explicit repeat or a go-back (including `threads-open`), even at the same SHA: new feedback needs a fresh review.

Load, read completely and execute `../../quality/review-fix/SKILL.md` on the card in this session, handing it the project rules, `assembly-line.codingModel` for its fix sub-agent and `assembly-line.routineModel` for its review sub-agent.

Then this session waits for CI once, as `prepare-pr`'s section 5 says (`../prepare-pr/SKILL.md`). Green goes on with no sub-agent. Only a red run starts one sub-agent on `assembly-line.codingModel` that fixes it, without asking and promoting nothing. The next step starts once CI is green or the fix needs a person.

### Straight to main

With `assembly-line.delivery` `main`, `prepare-pr` and `merge` start no sub-agent; this session does their work in a few commands:

- `prepare-pr`: `git push origin HEAD:<default branch>` (never force); write `## PR` as `- Compare (no PR): <compare URL base..HEAD>` with `card.py write`, set `prUrl` to that URL and `status` to `pr-created`, move the ticket to `assembly-line.reviewState`, and take verdict `done`. A rejected push is `blocked`.
- `review-fix` reviews the pushed range in place of a PR.
- `merge`: check CI on the default branch at `HEAD` (`gh run list --branch <default branch> --limit 1`, waited on once); green writes `## Merge` (`- Merged: already on <default branch> at <sha>`), moves the ticket to `assembly-line.doneState` and takes `merged`; red or no run stops at the gate as `merge` would.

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

A verdict with an entry in the stage's `return` in `./references/catalog.json` is failing. Go back to the latest step at or before this one that is, or holds, the entry's `to` stage, and run forward from there. Log each go-back as `line: return <stage> <verdict> -> <to> (<k>/<limit>): <reason>`, the reason in one line from the stage's reply and the finding or check that failed.

On the way forward, the stage that failed always runs again. A review stage that passed before the go-back (`security-review`, `a11y-check`) runs again only when `git diff --name-only <HEAD before the go-back>..HEAD` touches what it judges: for `security-review`, a file that would raise `touches-security` under `code`'s section 7; for `a11y-check`, a file that reaches a screen. Otherwise log `line: skip <stage> round <n>: go-back touched only <files>` and count the step as run with its earlier verdict.

Once the entry's `limit` is used up, its `past` decides: `needs-input` stops the run with `runStatus: needs-input`; `human` stops it with `runStatus: gate`, a question in `## Open Questions` and in chat. With auto gates on, `past: human` takes the entry's own recommendation instead and logs `line: auto-gate: <stage> past limit took <choice>`. An entry with no stated recommendation, or whose recommendation is `stop` (`judge` `not-ready`, `review-request` `skipped`, `merge` `threads-open`, `design-gate` and `research` `changes`), stops the run with `runStatus: needs-input` and logs `line: auto-gate: <stage> past limit took stop`. A verdict with no `return` entry moves on, and is logged.

## 5. Move to the next stage

When a step returns, log `line: step <n>/<total> <stage> <verdict>` to `## Decisions`, keep `runNext` on the stage in flight so Phase 0 can resume it, and start the next step without waiting, whatever the stage's file recommends. Post the user one line per stage: what it produced and what starts next.

This session is the only writer of `line: step` and `line: return` lines: one `line: step` line per step run, go-back reruns included, after it returns, and not again when a stop is reported.

After each step, apply the signals the stages raised: write the line in use to `{scratch}/line.json` (a `from` line as it is) and run `python3 "$SKILL_DIR/scripts/apply-signals.py" <card> {scratch}/line.json --done <steps run> --quiet`, with `--done` the number of steps run, adding `--auto-gates` when auto gates are on, so a signal never adds a human gate that auto gates would only approve. Run it in the same Bash call as the run log append below (`run-log.py ...; apply-signals.py ...`), one call per step. `$SKILL_DIR/scripts/apply-signals.py` applies the rows of `./references/signals.json` that match the card's `## Signals` to the steps not yet run. A row is the approval: ask no approval. With `--quiet`, `{"changed":false}` keeps the current line. Read any rejections or warnings even then; absent lists are empty. For each `"applied"` entry, post a line comment on the ticket (a `## Assembly line` heading, one sentence naming the signal, the stage that raised it, its evidence and the stage added or removed, then the changed line's JSON in `stages` form), log a `line: signal` entry, `line: signal <signal> <raisedBy> -> <change> <stage> (<comment link>)`, to `## Decisions`, and run the rest from the report's `"line"`. A line from the line file gets the file rewritten in `stages` form instead of a comment, and its path in place of the link. For each `"rejected"` entry, log `line: signal <signal> <raisedBy> rejected: <stage> <rule>` per error and keep the line. A resume reads the line file when it exists, else the latest line comment.

### Run log

Note `startedAt` and `endedAt` around each stage with `date -u +%Y-%m-%dT%H:%M:%SZ`. After every stage run (go-back reruns and parallel branches included), before applying signals, append one line with `$SKILL_DIR/scripts/run-log.py` to `assembly-line.runLog`.

```bash
python3 "$SKILL_DIR/scripts/run-log.py" append --log <assembly-line.runLog> --ticket <id> --kind <kind> --line <from> --stage <stage> --started-at <iso> --ended-at <iso> --verdict <verdict> --loops <n> --tokens <n> --changed-by <signal> --quiet
```

Keep `--quiet`: a successful append prints nothing; errors still print. Leave out a flag whose value is `null` or the default. `--log` is `assembly-line.runLog`; `--kind` is section 1's `kind`; `--line` is the line's `from` name, `null` for a `stages` line; `--loops` (`loops`) counts this stage's earlier runs; `--tokens` (`tokens`) is the sub-agent's harness total, left out for `judge`, `ui-review`, `security-review` and `review-fix`, which run in this session; a together group appends one line per stage it ran, all with the group's start and end times, and puts the group's harness total on its last stage's line only; `--changed-by` (`changedBy`) names the `"applied"` add signal for that stage; `--verdict` is the stage's `Verdict:`, or its `runStatus` when it stops without one. A failed append is logged as `line: run-log failed <stage>: <error>`, and the run goes on.

### Line board

Only in a queue of more than one ticket, run `$SKILL_DIR/scripts/board.py` once when each ticket's run stops, not after every stage. It writes nothing.

```bash
python3 "$SKILL_DIR/scripts/board.py" --cards <feature-recipe.cardsDir> --log <assembly-line.runLog>
```

`--cards` is `feature-recipe.cardsDir` and `--log` is `assembly-line.runLog`; leave a flag out for its default. It prints a ticket table, a stage table and a `Bottleneck:` line; the ticket's report line names the bottleneck. A failed board is logged as `line: board failed: <error>`, and the run goes on.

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

End the report with one line, **Next for the factory**: the one learning or skill fix from this run that would have saved the most, or `none` when the run found nothing. One item, not a plan.
