# Before starting a worker

Apply project and stage rules first. Use the normal worker for extra work requested by those rules or `with`, parallel branches, ambiguous input, script failure or `action: run`. Never treat an error as success. Read the current card **at dispatch**, including on a rerun, not when planning the line.

For `together`, try the leading stages in order in this session. Stop at the first that needs a worker: send only the remaining stages to one worker, which applies these same checks just before each later stage. Never preflight a later stage against stale state. Keep the original step, `Next stage:`, per-stage verdicts and stop rules. If all finish here, start no worker. A worker never merges.

## refactor, follow-ups, code-docs

`$SKILL_DIR` is the `assembly-line` skill folder, also under `recipe-relay`. Run from the project root:

```bash
python3 "$SKILL_DIR/scripts/preflight.py" <stage> <card>
```

Only `action: inline` means finish here instead of starting a worker. Use `card.py` for card edits. Keep the driver's prefix, `runNext`, headless stops and closing rules. Update `lastTouched`; return `done` only after all required work succeeds.

- **refactor** (one checkout only): the saved `refactor-base` wins, else the merge base with `origin/HEAD`. Pass `--base <sha>` for a known different merge base or the commit before work on the default branch. Confirm `head` is the work's current tip and all `paths` are actually tests or prose, not production inputs. Otherwise use the worker. Preserve pre-existing tests. Run the scoped checks for those paths per `../../refactor/SKILL.md` section 4 (no paths: log no checks in scope); never report an unrun pass. On failure use the normal stage. Close per section 5 with `refactor-base: <head>` and `none — no changed source files`.
- **follow-ups**: replace `## Follow-ups` (add after `## PR` if missing). For each `ignored` ref write `- <ref> — ignored — needs a person`. Preserve `fixed` lines verbatim between open questions and unattended decisions. When both lists are empty write `- none — no open items on the card`. Append `<prefix> follow-ups — <f> fixed, <n> ignored` to `## Decisions`. No PR or tracker changes.
- **code-docs**: only an explicit `docsDestination: none` skips drafting. Log `<prefix> docs skipped — docsDestination none`. Still execute sections 3–4 and the headless ending of `../../code-docs/SKILL.md` here, including tracker, work summary and `Next stage:` handling.

## merge

Leave straight-to-main delivery unchanged. For one work-card PR, run the read-only check in `../../merge/SKILL.md` section 1, with `--auto` only under auto gates. If it returns facts, run that skill here using them, **not** as approval: check proof when applicable and keep all thread, gate, resume, tracker and failure rules. If it returns `action: run`, or for service cards or multiple PRs, use the ordinary stage. Only the driver can merge, after approval under the existing gates; use `assembly-line.doneState`.
