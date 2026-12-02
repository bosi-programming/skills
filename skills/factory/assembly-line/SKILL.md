---
name: assembly-line
description: "Run the stages a ticket's line names, from its line comment or line file, each in its own sub-agent that takes its own recommendations: validate the line, go back on a failing verdict, stop at gates. Takes several tickets in turn. Use when the user wants tickets' lines run, or says \"run the line\" or \"assembly line\"."
---

# Assembly Line

Runs a ticket's line: the ordered stages its line comment names. It changes no stage's files. This session orchestrates; each stage runs in a sub-agent told to take every checkpoint's own recommendation, so this chat gets one line per stage, not a design question.

## Input

One or more ticket ids, and optionally `--auto` or `--no-auto`. Several tickets run one after another, in the order given: read and follow `./references/queue.md`. A parent with sub-issues is the work of `open-restaurant`.

With neither flag, auto gates are on. Under `open-restaurant` the caller always passes one, and its choice wins. The mode holds for the whole run; a resume keeps it, read from the card's `## Decisions` line `line: auto gates on|off`, logged once when the run starts.

## Settings

Read the keys below as `../../foundations/setup/references/config.md` says: look them up with `cat .bosi-skills/assembly-line.md ~/.bosi-skills/assembly-line.md 2>/dev/null`, the current folder first, then `$HOME`, then the default.

- `assembly-line.codingModel` (`''`): model for the test writers, the code writers and the fix agent.
- `assembly-line.routineModel` (`''`): model for `prepare-pr`, `code-docs` and the review sub-agent.
- `assembly-line.uiReviewerModel` (`''`): model for the UI reviewer.
- `assembly-line.reviewState` (`In Review`): tracker state once the PR is open. Empty skips the move.
- `assembly-line.doneState` (`Done`): tracker state once `merge` merges. Empty skips the move.
- `assembly-line.runLog` (`~/.bosi-skills/runs.jsonl`): the file the run log goes to.
- `assembly-line.lineFile` (`{cardsDir}/{ticket}.line.json`): the local line file. `{cardsDir}` stands for `feature-recipe.cardsDir` and `{ticket}` for the ticket id; the path is relative to the project root.
- `assembly-line.lineDestination` (`ticket`): where `plan-assembly-line` saves a line, `ticket` or `file`. This skill reads both places whatever it holds.
- `feature-recipe.cardsDir` (`./recipes`): the folder the line board reads cards from; look it up with `cat .bosi-skills/feature-recipe.md ~/.bosi-skills/feature-recipe.md 2>/dev/null`.

An empty model keeps the model this session runs on.

Project rules come from the body of `.bosi-skills/assembly-line.md`, its `## Guidance` and `## Learnings`, else from the body of `.bosi-skills/recipe-relay.md`. Paste them word for word under a `Project rules:` line at the end of every sub-agent prompt this skill writes, before any `Stage rules:`. A rule there beats a stage's default, never a stop condition in section 6.

## 1. Read the line

Read the line before any card exists. First the line file: the path `assembly-line.lineFile` names, with `{cardsDir}` and `{ticket}` filled in, holding the line's JSON object alone. Then, through the tracker tool, the ticket's line comment created last: the one whose json block parses to an object whose `"format"` is `assembly-line/1`. When both exist, the file wins. `./references/line-format.md` says what a line holds.

Stop and write nothing, naming `plan-assembly-line`, when:

- there is no line comment and no line file;
- the line's `ticket` names another ticket;
- the line holds `{"group": "sub-issues"}`, which is `open-restaurant`'s work (a `from` line is checked after validation, below).

Write the line's JSON to `{scratch}/line.json` and validate it before any stage runs. `$SKILL_DIR` is this skill's folder.

```bash
python3 "$SKILL_DIR/scripts/validate-line.py" {scratch}/line.json
```

When the output of `$SKILL_DIR/scripts/validate-line.py` has `"valid"` false, stop, write nothing, name each error's `stage` and `rule` (for a stage that lacks what it takes, the missing stage), and point the user to `plan-assembly-line`. When the line has `from`, use the validator's `"line"`, the expanded line, from here on, and check the `{"group": "sub-issues"}` stop on it.

Work out `kind` once, from the block the ticket's body carries: `## Bug report` is `Bug`; `## Why this shape` or `## Removes` is `Enablement`; `## Design deliverable` is `Design`; `## Before → after` is `Feature`; none of them is `null`.

## 2. Find or make the card

Follow `../feature-recipe/phases/phase-0-start.md` in this session, only up to the point it has a card, as an interactive invocation: take the task from what the user already said, don't write `runMode` to the card, and ignore its routing. Log the link to the line comment, or the path of the line file, to `## Decisions`, prefixed `line:`.

## 3. Run each stage

A step is one top-level item of the line: a stage name, a stage object (its `with` keys go into the prompt), or a parallel group. Run the steps one at a time.

Each stage runs in its own `general-purpose` sub-agent with full tool access, given the _Stage prompt_ below. `judge`, `ui-review`, `security-review` and `review-fix` run in this session instead, because they spawn their own sub-agents; hand each of them their own `Stage rules:` to paste into every sub-agent prompt they write.

Models: `assembly-line.codingModel` for test writers, code writers and the fix agent; `assembly-line.routineModel` for `prepare-pr` and `code-docs`. Hand both to `review-fix`, in place of the `recipe-relay` model keys, and `assembly-line.uiReviewerModel` to `ui-review`.

`prepare-pr` opens the PR ready for review, never as a draft, overriding its draft rule for deferred CI checks and its Headless rule that opens drafts. Tell it to skip its own review step, since `review-fix` reviews the diff; to skip its section 5, so it returns once the PR is open; and to move the task, in the tracker the card came from, to `assembly-line.reviewState` once the PR is open.

A `{"parallel": ["test", "code"]}` group follows _Cooking in parallel_ below. Any other parallel group starts every branch at once and ends when all end.

### Stage prompt

> Load and execute the stage's `SKILL.md` against the recipe card at `{card path}`, with the stage's `with` keys, if the line gives any. Follow its own `## Headless` section for every checkpoint it names, taking the recommendation it states, and log it to `## Decisions` prefixed `line:` (a person is running this, just not being asked). Never write a `line: step` or a `line: return` line to `## Decisions`: the driver writes them, once per step, after the stage returns.
> When auto gates are on, add the line `Auto gates: on` as its own line at the end of this prompt, before `Project rules:`. With it, a gate stage takes its own recommendation as its `## Auto gates` section says. Without it the stage never approves for a person.
> When a step follows this one, add the line `Next stage: <stage>` as its own line at the end of this prompt, after `Auto gates: on` and before `Project rules:`, naming the next step's stage (a parallel group's stages joined by `, `). `code-docs` reads it to leave `status` and `runStatus` to the stage that ends the line. The last step gets no such line.
> Do not read `../feature-recipe/references/headless.md`: this prompt holds what you need from it. Stop and return control once the stage's closing section is written. Do not set `runMode` on the card. Never merge, delete work written on purpose, force-push, rewrite history, run an irreversible migration, or change credentials or production. At one of those, or at a question with no reasonable default, stop: write an entry to `## Open Questions` with an id, the question, the options and your recommendation; set `runStatus` to `needs-input` for a one-way door or `blocked` when something external must change; set `runQuestion` to the id; leave `runNext`, `phase` and `phasesCompleted` alone; and log the stop to `## Decisions`. Return at most 100 words on what got decided, and end the reply with `Verdict:` and the stage's verdict. The rest stays on the card.

Before each stage, read its `.bosi-skills/<stage>.md` with `cat .bosi-skills/<stage>.md ~/.bosi-skills/<stage>.md 2>/dev/null` and take the body, its `## Guidance` and `## Learnings`. Paste it word for word under a `Stage rules:` line at the end of the stage's prompt, after `Project rules:`. In _Cooking in parallel_, the test writer gets the rules of `test`, and the code writer and the fix agent those of `code`. A stage rule beats the stage's default, never a stop condition in section 6; a project rule beats a stage rule.

### Cooking in parallel

Tests and code get written at the same time, by agents that cannot see each other's work. Run these steps every time a `test` and `code` group comes up, even when the task touches one repo. Each test writer, code writer and fix agent runs on `assembly-line.codingModel`.

1. **Interfaces.** Section 4 of `plan-code` writes `## Interfaces` to the card before either writer starts: for each repo the plan touches, the public names, their signatures and their files. Both writers code to that section and nothing else. A plan too vague to name them stops the run with `runStatus: needs-input`. A card resumed at Cooking with no such section gets one sub-agent that runs that section of `plan-code`.
2. **Writers.** Before spawning any writer, log each repo's `HEAD` to `## Decisions` as `line: parallel base <repo> <sha>`; a resume reads it there. For each repo, spawn its test writer and its code writer at once, both on the same branch and worktree: the repo's own checkout, on `{branch}`. Start every pair before waiting on any. Each writer commits only its own files, with `git commit -- <paths>`, and retries a commit that hits `index.lock`.
   - The **test writer** loads `test` (`../test/SKILL.md`) with the stage prompt, limited to its repo. It reads the Acceptance Criteria, Testing Strategy, `## TDD Test Mapping` and `## Interfaces`, and opens no file the code writer touches. It writes the tests, runs them and confirms they fail; an import error for a name that does not exist yet counts as a fail. It commits and marks each case written in `## TDD Test Mapping`. A test that already passes stays in and gets logged to `## Decisions` as `line:`, with its name. It stops after `test`'s section 3. Its reply lists each test file as one `Test: <path> — <command>` line, the command running that file alone and printing TAP where the runner can (`node --test --test-reporter=tap <file>`). A test that must hold without the code, such as a regression case on an existing name, goes in a file that does not import the new names.
   - The **code writer** loads `code` (`../code/SKILL.md`) with the stage prompt, limited to its repo, as its _Beside test_ section says. It reads the Solution, Implementation Plan, Config changes and `## Interfaces`, and opens no test file. It writes the code and commits, without adding tests, holding to `code`'s standards and plan-drift rules, minus the step that runs the tests.
3. **Prove red.** Once both writers return, prove each new test fails without the code. For each repo, write `{scratch}/<ticket>/prove-red-<repo>.json` with `repo`, `base` (the `line: parallel base` sha), `tests` (the `path` and `command` of each `Test:` line) and `exclude` (tracked paths that are not code, such as the work card), then run `prove-red.py`:

   ```bash
   python3 "$SKILL_DIR/scripts/prove-red.py" "{scratch}/<ticket>/prove-red-<repo>.json"
   ```

   Its report gives each test file a `verdict` (`red` or `weak`), its TAP results and a `weak` list. Log to `## Decisions`:
   - `line: red <path> — <n> of <m> fail without the code`, or `line: red <path> — fails without the code` when the file prints no TAP.
   - `line: weak <entry> passes without the code`, one for each `weak` entry. A weak test stays in, and the fix and taste agent is not told to change it. A file whose import fails reports as one red test, so a weak test hides in a file that imports a new name.
   - On exit 2 the script touched nothing: log `line: prove red skipped <repo>: <error>` and go on.
   - On exit 1 a code path still differs from `HEAD`: write an `## Open Questions` entry naming the paths, set `runStatus: blocked`, and stop the line.
4. **Fix and taste.** The `code` that follows the group is the fix and taste agent: one sub-agent loads `code` (`../code/SKILL.md`) again with the stage prompt, tests and code already on `{branch}`. It starts at step 2 of `code`'s section 2: run the tests and make the red ones pass by fixing the code, not the test, unless the test contradicts `## Interfaces` or the Acceptance Criteria. Then it runs the rest of `code`, skipping `code`'s section 5, since `review-fix` runs the one review after `prepare-pr`. `code` runs every project check itself, and those checks stay its hard gate.

### UI review

Load, read completely and execute `../../quality/ui-review/SKILL.md` on the card in this session, handing it the project rules and the model `assembly-line.uiReviewerModel` names.

Tell the latest `code` before it to screenshot into `{scratch}/ui-review/` once its checks pass: it clears the folder, brings the change up the way the project already does, screenshots every state of the changed surface the Acceptance Criteria name, then stops what it brought up. When it cannot bring the surface up, its summary says `none: <reason>`: the verdict is `inconclusive`, no reviewer starts, the reason goes on the card as `line:`, and the run moves on.

### Review and fix

When `prepare-pr` returns with a PR open, run `review-fix` at once, whatever the card's `status` or `runStatus`; do not wait for `code-docs` or for `runStatus: terminal`. If the run stopped on `blocked` or `needs-input`, skip it.

Load, read completely and execute `../../quality/review-fix/SKILL.md` on the card in this session, handing it the project rules, `assembly-line.codingModel` for its fix sub-agent and `assembly-line.routineModel` for its review sub-agent.

Once `review-fix` returns, one sub-agent on `assembly-line.codingModel` waits for CI on the PR and fixes it as `prepare-pr`'s section 5 says (`../prepare-pr/SKILL.md`), taking each fix without asking and promoting nothing. The next step starts once CI is green or the sub-agent stops on a fix that needs a person.

### Gates

With auto gates on, follow _Auto gates_ below. With them off, a stage with `gate: human` in the catalog (`merge`, `research` and `design-gate`) runs up to its gate in a sub-agent, which stops at `runStatus: gate`. The run writes the question to `## Open Questions`, posts it in chat, and stops. Resumed with the person's approval, the gate stage runs in this session. For `merge`, use `assembly-line.doneState` in place of `open-restaurant.doneState`: it moves the ticket there once the merge lands. Approval of `research` resumes it with verdict `approved`, and the line ends there. Approval of `design-gate` resumes it with verdict `approved`, and the line continues. A request for changes resumes it with verdict `changes`, and the line goes back to the latest `plan-code`.

When a run resumes after a gate or a `needs-input` stop, log the person's answer word for word as `line: gate answer <stage>: <answer>` to `## Decisions` before the stage resumes.

### Auto gates

With auto gates on, each gate takes its own recommendation and the line goes on; under `open-restaurant` the caller's choice wins. Log each one as `line: auto-gate: <stage> <gate> took <choice>`.

- `design-gate`, `research` and `qa` run in their sub-agent, told `Auto gates: on`, and return a verdict, never `runStatus: gate`. `design-gate` returns `approved` and the line continues; `research` returns `approved` and the line ends; `qa` takes its `qa1` recommendation.
- `merge` runs its steps up to its gate in a sub-agent told `Auto gates: on`, since the stage prompt forbids merging. When its `## Auto gates` section clears the PRs, run the merge in this session, with `assembly-line.doneState` in place of `open-restaurant.doneState`; otherwise stop at the gate as with auto gates off.
- A failed merge stops at the gate, with the merged, failed and pending lists. Never retry it.
- An unfinished park in `open-restaurant`, `blocked` and `needs-input` still stop the run.

## 4. Go back on a failing verdict

A verdict with an entry in the stage's `return` in `./references/catalog.json` is failing. Go back to the latest step at or before this one that is, or holds, the entry's `to` stage, and run forward from there. Log each go-back as `line: return <stage> <verdict> -> <to> (<k>/<limit>): <reason>`, the reason in one line from the stage's reply and the finding or check that failed.

Once the entry's `limit` is used up, its `past` decides: `needs-input` stops the run with `runStatus: needs-input`; `human` stops it with `runStatus: gate`, a question in `## Open Questions` and in chat. With auto gates on, `past: human` takes the entry's own recommendation instead and logs `line: auto-gate: <stage> past limit took <choice>`. An entry with no stated recommendation, or whose recommendation is `stop` (`judge` `not-ready`, `review-request` `skipped`, `merge` `threads-open`, `design-gate` and `research` `changes`), stops the run with `runStatus: needs-input` and logs `line: auto-gate: <stage> past limit took stop`. A verdict with no `return` entry moves on, and is logged.

## 5. Move to the next stage

When a step returns, log `line: step <n>/<total> <stage> <verdict>` to `## Decisions`, keep `runNext` on the stage in flight so Phase 0 can resume it, and start the next step without waiting for a reply, whatever the stage's own file recommends at its end. Post one line per stage to the user: what it produced and which stage starts next.

This session is the only writer of `line: step` and `line: return` lines. It writes one `line: step` line per step run, a go-back rerun included, after the step returns. A step that stops the run gets that one line, and not again when the stop is reported.

After each step, apply the signals the stages raised. Write the line in use to `{scratch}/line.json` (a `from` line as it is) and run `$SKILL_DIR/scripts/apply-signals.py` with `--done` set to the number of steps run: `python3 "$SKILL_DIR/scripts/apply-signals.py" <card> {scratch}/line.json --done <steps run>`. It reads `## Signals` on the card and applies the matching rows of `./references/signals.json` to the steps not yet run. A row is the approval: ask no approval. For each entry in `"applied"`, post a line comment on the ticket (a `## Assembly line` heading, a sentence naming the signal, the stage that raised it, its evidence and the stage added or removed, then the changed line's JSON in `stages` form), log a `line: signal` entry, `line: signal <signal> <raisedBy> -> <change> <stage> (<comment link>)`, to `## Decisions`, and run the rest from the report's `"line"`. When the run took its line from the line file, rewrite the line file with the changed line in `stages` form instead of posting a comment, and log its path in place of the comment link. For each entry in `"rejected"`, log `line: signal <signal> <raisedBy> rejected: <stage> <rule>` for each of its errors and keep the line. A resume reads the line file when it exists, else the line comment created last.

### Run log

Note `startedAt` before each stage starts and `endedAt` when it returns, both from `date -u +%Y-%m-%dT%H:%M:%SZ`. After every stage run, before applying signals, append one line with `$SKILL_DIR/scripts/run-log.py` to the file `assembly-line.runLog` names. Go-back reruns and each parallel branch count as a stage run.

```bash
python3 "$SKILL_DIR/scripts/run-log.py" append --log <assembly-line.runLog> --ticket <id> --kind <kind> --line <from> --stage <stage> --started-at <iso> --ended-at <iso> --verdict <verdict> --loops <n> --tokens <n> --changed-by <signal>
```

Leave out a flag whose value is `null` or the default.

- `--log` is `assembly-line.runLog`.
- `--kind` is the `kind` from section 1; `--line` is the line's `from` name, `null` for a line written out in `stages`.
- `--loops` (`loops`): how many times this stage already ran in this run, `0` on its first run.
- `--tokens` (`tokens`): the harness total for the stage's sub-agent; always left out for `judge`, `ui-review`, `security-review` and `review-fix`, which run in this session.
- `--changed-by` (`changedBy`): the signal name from an `apply-signals.py` `"applied"` add entry for that stage.
- `--verdict` is the stage's `Verdict:`, or its `runStatus` (`blocked`, `needs-input`, `gate`) when it stops without one.

A failed append (exit 1 or 2) is logged to `## Decisions` as `line: run-log failed <stage>: <error>`, and the run goes on.

### Line board

After each run log append, run `$SKILL_DIR/scripts/board.py`. It writes nothing.

```bash
python3 "$SKILL_DIR/scripts/board.py" --cards <feature-recipe.cardsDir> --log <assembly-line.runLog>
```

- `--cards` is `feature-recipe.cardsDir` and `--log` is `assembly-line.runLog`; leave a flag out for its default.
- It prints a ticket table of every running card, a stage table and a `Bottleneck:` line. When the ticket table lists more than one ticket, that step's report line names the command.
- A failed board (exit 1 or 2) is logged to `## Decisions` as `line: board failed: <error>`, and the run goes on.

## 6. Stop conditions

Stop only at the line's end (`runStatus: terminal`), at a gate (`runStatus: gate`) that auto gates did not take, or when a stage reports `blocked` or `needs-input` in `runStatus`; never merely because a stage finished. On a stop, report the open question to the user directly in this chat, after section 7 and section 8. Running this skill again on the same ticket resumes at the step after the last `line: step` line. In a queue, a stop ends that ticket's run, not the queue.

## 7. Close down

While the run goes on, handle a stalled stage as `./references/stalls.md` says, with the prefix `line:`.

At every stop, before the chat report, end every sub-agent and background shell this line started (`TaskStop` in Claude Code), a dev server brought up for screenshots included, and any process still running on a port or pid it noted. Leave alone what it did not start. Log `line: closed down <n> agents, <n> shells` to `## Decisions`, naming anything that would not stop, and put it in the chat report.

## 8. Learnings

After section 7, read `## Decisions` from after the last `line: learnings checked` line, or from the top when there is none, for:

- each `line: return` line: a stage that went back, and why;
- each `line: gate answer` line: a person who corrected or redirected a stage;
- a stage that stopped `blocked` or `needs-input` for a reason a rule would have prevented.

A learning is a rule that would have prevented one of these. Write each to `## Learnings` of the `.bosi-skills/` file of the skill whose behaviour it changes, as `## Writing a learning` in `../../foundations/setup/references/config.md` says. Log `line: learning <file> <rule>` to `## Decisions` for each, and name each in the report. Then log `line: learnings checked`, even when it writes nothing. In a queue, run this per ticket.
