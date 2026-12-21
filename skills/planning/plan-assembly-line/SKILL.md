---
name: plan-assembly-line
description: Suggest each ticket's line of stages from its body, the stage catalog and the saved line for its kind, validate it, let the engineer confirm or edit it (or auto-approve), and save it as a ticket comment or a line file. Use after plan- work, for tickets that need a line, or on "plan the line".
---

# Plan Assembly Line

Suggests and saves each ticket's line: the ordered stages `assembly-line` runs for it. It never runs the line. It writes nothing before a line is approved, by the engineer or, with auto approve on, by the validator.

## Input

One or more ticket ids. `plan-work` hands over the ids of the tickets it just saved, in its step 7 (`../plan-work/SKILL.md`). The engineer can also type them. Each ticket id may be a parent with sub-issues.

## 1. Read each ticket

Through the tracker tool in this session, read each ticket's body and comments. `../../factory/assembly-line/references/line-format.md` says what a line holds; read it here, and read `../../factory/assembly-line/references/catalog.json` for the stages.

A comment is a line comment when its json block parses to an object whose `"format"` is `assembly-line/1`. If the ticket has one, take the one created last. It is the starting suggestion. Saving posts a new line comment, which wins; the old one stays.

Read the line file too: the path `assembly-line.lineFile` names, read as in _Run log_ below. When it exists, it is the starting suggestion and wins over any line comment, as it does in `assembly-line`.

## 2. Suggest a line

Read the stages from `../../factory/assembly-line/references/catalog.json`. Offer only stages in that catalog. Every line ends at `merge`, except a `spike` line, which ends at `research`, the human gate, and starts at `judge` unless the ticket is marked (below).

Start from the saved line that matches the ticket's kind. The saved lines are the files in `../../factory/assembly-line/references/lines/`: `feature`, `bug`, `small-fix`, `parent` and `spike`. Pick by kind, in this order:

- A body with both `## Questions` and `## Output`: `spike`. Check this first.
- A parent with sub-issues: `parent`. Its sub-issues join the list and get lines of their own. The saved line holds `{"group": "sub-issues"}`.
- No criterion tagged `[unit]`, `[int]`, `[e2e]` or `[story]`: `small-fix`.
- Title type `fix`: `bug`.
- Otherwise: `feature`.

Then apply these rules as `drop` and `add` edits on that saved line, each with `from`:

- The next two rules skip `spike` and `parent`. Drop only stages on the saved line, including members of `together`.
- Drop `ui-review` unless the ticket has a design to compare with: an attached design image, or a `## Design` section with a link. A `## Design` that says the screens use defaults, or a `- No visual change:` line, does not count; with no design `ui-review` can only end `inconclusive`. Drop `a11y-check` unless the ticket has such a design or a criterion tagged `[ui]` or `[story]`. On `small-fix`, add `ui-review` right after `code` when it has a design, and `a11y-check` right after `ui-review` (or after `code`) when its own rule holds.
- Drop `code-docs` unless the title type is `feat` or a criterion is tagged `[docs]`. On `small-fix` with `[docs]`, add `code-docs` after `refactor` (after `review-fix` if `refactor` is dropped), before `merge`.

- Then apply each rule in `## Guidance` of `.bosi-skills/plan-assembly-line.md` (current folder, then `$HOME`) as a `drop` or `add` edit, such as a project that keeps no docs dropping `code-docs`.

- Marker: a ticket whose body holds the whole line Planned with `plan-work`. (trimmed, anywhere in the body) has passed `plan-work`'s own readiness check. On a ticket with no sub-issues, or on a sub-issue, add `"planned": "plan-work"` to the line and drop `judge`. A parent keeps `judge`, marker or not, and gets no `planned`. A marked ticket that starts at `judge` on its last line comment loses `judge` too; the old comment stays.

If the ticket already has a line, start from it and change only what the rules require. A ticket without the marker starts at `judge`.

Each suggestion carries one or two sentences of why.

### Run log

The run log tells which stages earned their place for tickets of the same kind. Work out the kind, passed as `--kind`, from the block the ticket's body carries: `## Bug report` is Bug; `## Why this shape` or `## Removes` is Enablement; `## Design deliverable` is Design; `## Before → after` is Feature. A ticket with no kind block has no kind: skip the log for it.

Read the key `assembly-line.runLog` as `../../foundations/setup/references/config.md` says: `cat .bosi-skills/assembly-line.md ~/.bosi-skills/assembly-line.md 2>/dev/null`, the current folder first, then `$HOME`, then the default `~/.bosi-skills/runs.jsonl`. When the default holds, leave `--log` out. In the command below, `$SKILL_DIR` is this skill's folder.

```bash
python3 "$SKILL_DIR/scripts/stats.py" --kind <kind> --log <assembly-line.runLog> --compact
```

`$SKILL_DIR/scripts/stats.py` prints one json object. Each stage in it has a `suggestion` and a `because`:

- `add`: a signal added the stage in more than half its runs. Show it only for a stage the line lacks.
- `look`: the stage failed in a quarter or more of its runs. Show it only for a stage the line holds.
- `cut`: the stage never failed. Show it only for a stage the line holds.

Compact output omits stages with no suggestion (including fewer than 5 runs); `tickets: 0` means no matching tickets. Show each `because` as it stands. A suggestion from the log is shown and not applied: the engineer decides. When the script exits 1 or 2, or the log has no runs, planning goes on without the log, and the table says why.

## 3. Validate each line

Write each suggested line to `{scratch}/<ticket>.line.json` as the full line object from `../../factory/assembly-line/references/line-format.md`, with `format` (`assembly-line/1`), `ticket` and `stages`, not a bare list of stages. When the line carries `planned`, the file holds it too. When the line starts from a saved line, the file holds `from`, with `drop` and `add`, in place of `stages`. In the command below, `$SKILL_DIR` is this skill's folder.

```bash
python3 "$SKILL_DIR/../../factory/assembly-line/scripts/validate-line.py" {scratch}/<ticket>.line.json --compact
```

Run the validator, `$SKILL_DIR/../../factory/assembly-line/scripts/validate-line.py`, on every line before showing it. It prints a json object with `"valid"` and a list of errors, and for a `from` line the expanded stages under `"line"`; show those expanded stages, not the `from` form. Exit `0` means valid, `1` invalid, `2` a usage error.

Fix a suggestion of your own that fails, then run it again. For an error on a line the engineer edited, show its `stage` and `rule`. For a `takes-met` error, show the stage to add: the stage named after `delivered by` in the message. If the message says no stage in the catalog delivers it, say that.

## 4. Show and approve

Show one table of every ticket: the line, why, a "From the run log" column and the validator result. The "From the run log" column carries each `because` verbatim, or `-` when there is none. Suggestions from the log are not applied; the engineer edits the line to take one, and the edit is validated again. The engineer confirms or edits each line.

Nothing is written before the engineer approves. An edit is validated again. A line the validator rejects is not saved: show the errors and ask again. The engineer may approve some tickets and not others; only the approved ones go on to step 5.

Auto approve skips the wait. Read `plan-assembly-line.autoApprove` as `../../foundations/setup/references/config.md` says: `cat .bosi-skills/plan-assembly-line.md ~/.bosi-skills/plan-assembly-line.md 2>/dev/null`, the current folder first, then `$HOME`, then the default `false`. The request beats the setting: `--auto` turns it on and `--no-auto` turns it off for this run. With it on, show the table and go on without waiting: every line the validator accepts counts as approved and goes to step 5. A line the validator rejects is not saved; the table shows its errors, and the reply names it. Suggestions from the run log stay unapplied.

## 5. Save

Save each line where `assembly-line.lineDestination` says, read as in _Run log_ (default `ticket`). The request beats the setting: "save it locally" means `file`, "post it on the ticket" means `ticket`. `plan-work` passes on what the user picked.

**`file`.** Write the approved line to the path `assembly-line.lineFile` names (default `{cardsDir}/{ticket}.line.json`), with `{cardsDir}` replaced by `feature-recipe.cardsDir` (`./recipes`; `cat .bosi-skills/feature-recipe.md ~/.bosi-skills/feature-recipe.md 2>/dev/null`) and `{ticket}` by the ticket id, relative to the project root. Make the folder if it is missing. The file holds the approved line as the JSON object alone, the `from` form as approved, not the expanded stages: no heading, no prose. An existing file is overwritten; show its line in the table in step 4 first. The tracker gets no comment.

**`ticket`.** Post one comment per ticket, using the tracker tool the session has. Use the shape in `../../factory/assembly-line/references/line-format.md`: a `## Assembly line` heading, the why in a sentence or two, and one json block holding exactly the approved line (with `planned` when set): the `from` form as approved, not the expanded stages.

Never edit or delete an old line comment. A new comment replaces it, because the one created last wins.

If the destination is `ticket` and the session has no tracker tool, stop before writing and show the lines.

## 6. Read back

The skill reads it back: fetch each saved comment, parse its json block and check that it matches the approved line. For a line file, read the file and parse it the same way. A difference is reported, and the skill does not post again unless the engineer asks.

Reply with a link per ticket, or a path per ticket for a line file, and which tickets were not saved and why. With auto approve on, the reply says the lines were approved without asking.
