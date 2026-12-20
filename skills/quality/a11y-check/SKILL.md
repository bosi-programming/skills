---
name: a11y-check
description: "Scan each changed screen of the running app with axe-core through Playwright, walk it by keyboard against the accessibility standard, and write ## Accessibility to the work card: pass, fail or inconclusive. Stage after code when a change reaches a screen. Use to check focus order, focus indicators, traps and contrast, or to redo this check."
---

# a11y-check

The stage after `code` when a change reaches a surface a person sees. It checks
the running screen, which `better-code-review` cannot do: that review reads
`../code-standards/Frontend/Accessibility.md` against the diff only.

It runs as an ordinary sub-agent stage under `assembly-line`, and also runs
alone. When a driver hands project rules, paste them word for word under a
`Project rules:` line at the end of the prompt. Prefix each log line `relay:`
under `recipe-relay`, `line:` under `assembly-line`, `unattended:` in a
headless run, and `a11y-check:` when run alone.

## Input

The path to a work card, the markdown file that carries a task from one stage
to the next, shaped `../../factory/feature-recipe/references/recipe-card-template.md`.
Its `task` names the ticket. Its `## Solution` names the changed screens as
routes, and any dialog or single-page route change among them.

With no card, stop and write nothing.

## Output

The same card, with this stage's parts written:

- `## Accessibility` — the first line is `Verdict: <pass|fail|inconclusive>`;
  `inconclusive` adds a `Reason: <text>` line; then one line naming the
  screens and checks run, the commit the app ran at, and the token, id or seeded record
  each screen was opened with, so a later stage can rerun what this one saw;
  then one line per `critical` or `serious` finding as
  `- <screen> — <rule> — <severity> — <detail>`. A check with no finding gets
  no line. A second run on the same card
  appends a `### Round <n>` block instead of replacing the section.
- `## Quality Gate Results` — the `moderate` and `minor` findings, only there.
- `## Decisions` — one line for the verdict, and the reason for `inconclusive`.
- `## Open Questions` — only when a headless run stops.
- `lastTouched`.

The verdict is `pass`, `fail` or `inconclusive`. The stage leaves `phase`
and `phasesCompleted` alone, and never edits code.

## Settings

Resolve the keys the settings folder `../../foundations/setup/references/config.md` describes,
without opening that file:
`cat .bosi-skills/a11y-check.md ~/.bosi-skills/a11y-check.md 2>/dev/null`, the current
folder first, then `$HOME`, then the default:

- `a11y-check.devCommand` — the command that starts the app. Default `''`.
- `a11y-check.baseUrl` — where the app answers. Default `''`.

## 1. Reach the app

1. Either key empty: the verdict is `inconclusive` and the reason names the
   empty key. Start no process.
2. Read the routes `## Solution` names and join each to `a11y-check.baseUrl`.
   None named: `inconclusive`, reason "`## Solution` names no route".
3. Start `a11y-check.devCommand` in the background and wait for
   `a11y-check.baseUrl` to answer. Judge how long from the command's output
   and the app's size, up to 10 minutes. If it never answers: `inconclusive`.
4. The stage stops the process it started when it ends, whatever the verdict.

## 2. Scan

Per screen, run axe-core through Playwright in Chromium. Use the project's own
`playwright` and `@axe-core/playwright` when installed; otherwise install them
in a throwaway folder, `{scratch}/a11y-check/`. If either cannot be loaded or
installed, the verdict is `inconclusive`, with a reason naming the tool.

Open the page from `browser.newContext()`, because `@axe-core/playwright` rejects a page from `browser.newPage()`. When the installed Playwright wants a Chromium build the machine lacks, launch the cached one by `executablePath`.

Each axe violation becomes one finding, with axe's rule id as the rule and its
`impact` as the severity. This covers colour contrast.

## 3. Keyboard walk

Tab through each screen, record the focus order, and check it against
`../code-standards/Frontend/Accessibility.md`. Test each way out of a dialog
(`Escape`, each close button, a backdrop click, the confirm action) from a
freshly opened dialog, one way per opening, never after another action has
closed it. When a way out confirms an action that changes data, such as a
delete or a cancel, open the screen again with fresh data before the next way
out: never reuse a token or record an earlier confirm already changed, since
the screen would then show that earlier result. Read the focused element's
full text or accessible name; never cut it before comparing. Each finding carries one rule id:

- `keyboard-reach` — an element with a click listener (found by
  `DOMDebugger.getEventListeners` over the Chrome DevTools Protocol, or by
  `[onclick]`) or a native control that Tab never reaches, or a `tabindex`
  other than `0` or `-1`. `serious`. Sections 1 and 4.
- `keyboard-trap` — focus stops moving. `critical`. Section 4.
- `aria-hidden-focusable` — focus lands inside `aria-hidden="true"`.
  `critical`. Section 4.
- `focus-indicator` — no visible change between the focused and unfocused
  styles. `serious`. Section 5.
- `modal-focus` — a dialog `## Solution` names fails to move focus in, hold
  it, close on `Escape` or return focus. `critical`. Section 6. Else `n/a`.
- `route-focus` — a single-page route change `## Solution` names leaves focus
  off `<main>` or `<h1>`. `serious`. Section 7. Else `n/a`.

## 4. Verdict

Severities are `critical`, `serious`, `moderate` and `minor`. Any `critical`
or `serious` finding: `fail`. None: `pass`. The reasons in sections 1 and 2:
`inconclusive`.

`moderate` and `minor` findings never send work back: log them to
`## Quality Gate Results`. On `fail` the line goes back to the latest `code`
with the findings, and runs this stage again; at most twice, then
`needs-input`. This stage does not run `code` itself.

Write the verdict and the `critical` and `serious` findings to
`## Accessibility`, as _Output_ says; a second run on the
same card appends a block headed `### Round <n>`, `Round <n>` counting from 2, instead of replacing it.
Log the verdict to `## Decisions`, update `lastTouched`, and end with the verdict.

## Headless

In a headless run (`../../factory/feature-recipe/references/headless.md`, which the driver already loaded):

- Nothing in it waits on a person.
- Prefix each log line `unattended:`.
- It never edits code, merges, force-pushes or deletes work written on purpose.

### Ending a run

This applies to a person's headless run of this skill, not under
`recipe-relay`. On a third `fail`, or a question with no reasonable default:

1. Write an entry to `## Open Questions`.
2. Set `runStatus: needs-input` and `runQuestion` to its id.
3. Leave `runNext`, `phase` and `phasesCompleted` alone.
4. Log the stop to `## Decisions`.

## Stage rules

A `Stage rules:` line in your prompt means a driver already read them: follow
those and read nothing more. Run alone, run
`cat .bosi-skills/a11y-check.md ~/.bosi-skills/a11y-check.md 2>/dev/null` before step one
and follow its body, `## Guidance` and `## Learnings`, as
`../../foundations/setup/references/config.md` says. They beat this skill's
defaults, never its stop conditions. Paste them under a `Stage rules:` line at
the end of every sub-agent prompt you write.
