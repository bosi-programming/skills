# evals

Three harnesses. Each runs a case many times and prints pass@k and pass^k.

| Harness | Cases | Command |
| --- | --- | --- |
| Scenarios | `skills/*/*/evals/scenario-*.json` | `python3 evals/scripts/run_scenarios.py` |
| epistemic-action (Suite A) | `gen_cases.py` → `evals/epistemic-action/*/case.yaml` | `python3 evals/scripts/run_suite_a_p.py` |
| summarize-llm-response | `skills/foundations/summarize-llm-response/evals/evals.json` | `run.py`, then `score.py` |

## pass@k and pass^k

- A trial passes only when every grader or assertion passes. `skill-fired` is an indicator and does not count.
- pass@k: the chance at least one of k trials passes.
- pass^k: the chance all k pass. Read it as "can I rely on this run after run".
- Both use the unbiased estimate over n trials, averaged over cases, for k = 1, 3, 5, 10.
- A k above a case's trial count shows `n/a`. Every harness runs 10 trials by default.

## Cost

- The scenario report prints the mean cost per trial for each arm.
- It prints the `with`/`without` cost ratio over scenarios both arms ran: the sum of per-scenario means, `with` over `without`.
- A ratio above 1 means the skill costs more than the bare model. Read it next to pass@k: a skill should earn its cost.

## Isolation

Every harness runs `claude -p` with `--setting-sources project` and `--strict-mcp-config`.

- User settings stay out. Without this, a `language` setting changes the output language, and the English checks fail it.
- The user's `CLAUDE.md` stays out. It would otherwise help the baseline arm.
- The `with` arm copies the skill from this working tree into `<sandbox>/.claude/skills/`, without its `evals/`. The plugin cache can lag the repo.
- The scenario runner denies `Read`, `Glob` and `Grep` on `~/.bosi-skills/**`, and puts `home_settings_guard.py` in each sandbox as a `PreToolUse` hook that denies any call naming the home settings folder, `cat` included. A run sees no settings folder. A trial that still reads one is dropped and counted.
- A fake `HOME` is not an option: `claude` then runs logged out.

## Scenarios

```bash
python3 evals/scripts/run_scenarios.py --skill plan-work --trials 10
python3 evals/scripts/run_scenarios.py --report-only
```

- `with`: the prompt starts with `/<skill>`, and the runner adds the prefix when the prompt lacks it. `without`: the prefix is removed.
- No `allow_tools`: read tools only. With `allow_tools`: those tools.
- `{DATE}` and `{SANDBOX}` are filled in the prompt, `seed_files` and `file_exists` paths.
- `path` lists sandbox folders put at the front of `PATH` for `setup` and the trial, such as a `bin/` holding a stub `java` so a run sees no working Java.
- `"install": "tree"` installs the whole `skills/` tree as a plugin named `bosi` through `--plugin-dir`, so links like `../../foundations/setup/` resolve; the `with` arm then calls `/bosi:<skill>`. Use it for a skill that reads other skills' files.
- `setup` is a list of shell steps run in the sandbox before the trial, such as building a git repo with a local bare remote. A failing step stops the trial.
- A `shell` assertion runs `command` in the sandbox after the trial. It passes on exit 0, and on `contains` / `not_contains` against stdout when given. Use it to check what the skill did, not what it said: a commit header, a branch that was or was not pushed.
- A `tool_called` assertion passes when the run called the tool named in `value` at least `min` times (default 1) without an error, such as `Agent` for a skill that must hand a unit to a sub-agent.
- A scenario that allows `Agent` gets a system note pointing the run at `ToolSearch`: in `claude -p` the sub-agent tool is deferred, and without the note the run reviews in one context and says it has no sub-agent tool.
- Trials run in parallel and share `/tmp`. A run that writes a fixed `/tmp` path can read another trial's file; when a scenario fails that way, rerun it with `--jobs 1`.
- `gh` is always denied and runs logged out (`GH_CONFIG_DIR` points into the sandbox, token variables are dropped), so no trial can reach GitHub.
- Each trial keeps `transcript.jsonl`, `output.md` and `result.json` under `evals/.runs/scenarios/<model>/<skill>/<scenario>/<arm>/trial<N>/`. Reruns skip trials that already have a result.

## Compare assembly lines

```bash
python3 evals/scripts/compare_lines.py --trials 3
python3 evals/scripts/compare_lines.py --report-only
```

- Runs `assembly-line` and `assembly-line-lite` with Claude Code, not Freehand. Each trial uses two model sessions per scenario.
- Both get the same ticket, local repo, model, tools and assertions. The first driver alternates each trial.
- `--scenario discount-plan` checks the plan and approval stop without code changes.
- `--scenario discount-code` checks the implementation and its tests using Node, before PR creation.
- Each pair matches model, scenario and trial. The report excludes incomplete pairs, runner errors, settings leaks and missing usage.
- Pass counts cover both drivers on all retained pairs. Delegating to an agent fails Lite.
- Token, time and USD means use only pairs passing on both sides. Savings compare the two mean token totals.
- Tokens include input, output, cache reads and cache writes, summed across models in the CLI's final result.
- Seconds measure elapsed time around the entire Claude process, including waits for workers.
- Cache counts are included in `tokens`, not additional. Compare `cost` separately because cache pricing differs.
- Results stay under `evals/.runs/compare-lines/`. Use a fresh `--out` directory after changing skills or scenarios; existing trials are reused.
- `--report-only` reads saved results without model calls. Use the same `--model` and `--out` as the run.

Freehand tracks usage per session, not per ticket. `freehand trace <session-id>` shows calls; `freehand stats --by-model` aggregates sessions.
Neither driver's stage log measures the whole session. Don't compare it against a whole-session total.

## Baseline

`evals/baseline.json` keeps, per model, skill, scenario and arm, the passes, trial count and mean cost, so a later edit has something to beat after `evals/.runs/` is gone. Rebuild it from run folders, oldest first; a later folder replaces a scenario's trials whole:

```bash
python3 evals/scripts/baseline.py evals/.runs/scenarios-base evals/.runs/scenarios-after
```

## Judge validation

The Suite A `llm` graders are a Haiku judge with three votes. To check them against a person:

```bash
python3 evals/scripts/judge_labels.py sample
open evals/.local/judge-labels/label.html
python3 evals/scripts/judge_labels.py score ~/Downloads/labels.json
python3 evals/scripts/judge_labels.py score ~/Downloads/labels.json --split test
```

- `sample` draws 100 past judge verdicts, as balanced between pass and fail as the data allows, spread across graders.
- The page hides the judge's verdict. Label with `p` and `f`; labels stay in the browser until downloaded.
- `score` splits the labels 16/44/40 into train, dev and test, stratified by the human label, and reports TPR and TNR.
- Tune the judge on dev. Run `--split test` once, at the end.
