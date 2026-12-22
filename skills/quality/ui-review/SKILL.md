---
name: ui-review
description: "Compare screenshots of changed screens against the ticket’s design. Report visual differences by severity on the work card."
---

# ui-review

The stage after `code` when the change reaches a surface a person sees.
`recipe-relay` runs its UI review through this skill, and it also runs alone.
When a driver hands project rules, paste them word for word under a
`Project rules:` line at the end of the reviewer's prompt. Prefix each log line
`relay:` under `recipe-relay`, `unattended:` in a headless run, `ui-review:`
when run alone.

## Input

Path to a work card shaped like
`../../factory/feature-recipe/references/recipe-card-template.md`. Its `task` names the
ticket that carries the design. Its `## Solution` names the changed surface.
The screenshots are in `{scratch}/ui-review/`, captured by `code`'s fix and
taste step.

With no card, stop and write nothing. With that folder empty or missing, or a
summary that says `none: <reason>`, the verdict is `inconclusive` with the
reason, and no reviewer starts.

## Output

Update the same card:

- `## UI Review` — the verdict and each critical and major finding with its
  design region and screenshot.
- `## Quality Gate Results` — minor findings, only there.
- `## Decisions` — the verdict line, and the reason when `inconclusive`.
- `## Open Questions` — only when a headless run stops.
- `lastTouched`.

The verdict is `pass`, `fail` or `inconclusive`. The stage leaves `phase` and
`phasesCompleted` as they are, and never edits code or takes screenshots.

## Settings

Resolve the key from the settings folder as `../../foundations/setup/references/config.md`
describes, without opening that file:
`cat .bosi-skills/recipe-relay.md ~/.bosi-skills/recipe-relay.md 2>/dev/null`, current
folder first, then `$HOME`, then the default:

- `recipe-relay.uiReviewerModel` — the model of the reviewer sub-agent. Default
  `''`, which keeps the model the session runs on.

## 1. Design

The design is the image attached to the task, read with whatever tool the
session has for the tracker. A design-tool frame the task links may settle a
region the image leaves unclear, but never stands in for a missing image. No
design at all makes the verdict `inconclusive`. The reviewer never guesses the
design from the task's text.

## 2. Compare

Spawn one sub-agent on `recipe-relay.uiReviewerModel`. It never starts the app
and takes no screenshots: it judges the ones in `{scratch}/ui-review/`.

Walk the design top to bottom and name, for each difference, the design region
and the screenshot it comes from. Rate it: critical when the changed surface is
missing, blank or broken; major for a wrong component or structure, a missing or
extra field, wrong content or order, or a state the design shows that the build
lacks; minor for small spacing, colour or weight drift and anything the image
cannot settle. Judge what a person sees, not the code. Write the verdict and the
critical and major findings to a `## UI Review` section on the card, as
_Output_ says.

## 3. Verdict

Any critical or major finding: `fail`. None, or only minor: `pass`. No
screenshots or no design: `inconclusive`.

Minor findings never send work back: log them to `## Quality Gate Results`. On
`fail` the line goes back to the latest `code`, with the screenshots' paths and
the critical and major findings, then runs this stage again; at most twice, then
`needs-input`. This stage does not run `code` itself. A second run on the same
card appends a `Round <n>` block to `## UI Review` instead of replacing it.

Log the verdict to `## Decisions`, update `lastTouched`, and end with the
verdict.

## Headless

The driver already loaded `../../factory/feature-recipe/references/headless.md`:

- Never wait for input.
- Prefix each log line `unattended:`.
- Never edit code, merge, force-push or delete intentional work.

### Ending a run

Outside `recipe-relay` (which stops a third `fail` in section 4), on a question without a reasonable default:

1. Write an entry to `## Open Questions`.
2. Set `runStatus: needs-input` and `runQuestion` to its id.
3. Leave `runNext`, `phase` and `phasesCompleted` alone.
4. Log the stop to `## Decisions`.

## Stage rules

Follow the prompt's `Stage rules:` without rereading. Otherwise, before step one,
run `cat .bosi-skills/ui-review.md ~/.bosi-skills/ui-review.md 2>/dev/null`
and apply `## Guidance` and `## Learnings` per `../../foundations/setup/references/config.md`.
These rules override defaults, not stop conditions. Append them under `Stage rules:`
to every sub-agent prompt.
