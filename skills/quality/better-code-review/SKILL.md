---
name: better-code-review
description: "Review branches, PRs or diffs for Standards, Spec and Tests. Use HTML, --headless text or --slack for PRs linked in Slack."
metadata:
  based-on: "Matt Pocock's code-review skill"
  adapted-by: Felipe Bosi
---

Review the diff from the fixed point to `HEAD` on three independent axes, even with one reviewer. Show three HTML tabs, Spec first.

- **Standards** — repo rules, then `code-standards` for gaps.
- **Spec** — fidelity to the issue, PRD or spec. For PRs look for a tracker link in the description, else a letters-dash-digits issue key like ABC-123 in the title.
- **Tests** — test quality against repo and fallback rules, and coverage that catches regressions in each changed behaviour.

## Process

Before step 1, resolve the mode as _Default mode_ says and state it in one
line, with where it came from:

```
defaultMode: page (from ~/.bosi-skills/better-code-review.md)
```

The source is the file the `cat` printed the key from, `request` when the request or
a caller named the mode, or `built-in default` when neither file sets it. A
headless run skips this line, since _Headless_ allows nothing but findings.

### 1. Pin the fixed point

Use the user's ref (SHA, branch, tag, `main`, `HEAD~5`, etc.). If missing, ask interactively; in _Headless_ use its default.

Validate with `git rev-parse <fixed-point>`. Capture `git diff <fixed-point>...HEAD` once (merge base) and list commits with `git log <fixed-point>..HEAD --oneline`. Stop before selecting reviewers on invalid ref or empty diff.

### 2. Identify the spec source

Look for the originating spec, in this order:

1. Issue references in the commit messages or branch name — Linear keys (`ABC-123`, `XYZ-42`) fetched with the Linear MCP `get_issue`; GitHub issues and PRs (`#123`, `Closes #45`) fetched with `gh issue view` / `gh pr view`.
2. A path the user passed as an argument.
3. A PRD/spec file under `docs/`, `specs/`, or `.scratch/` matching the branch name or feature.
4. If nothing is found, ask the user where the spec is. A headless run skips the Spec axis instead; see _Headless_. If they say there isn't one, the **Spec** sub-agent will skip and report "no spec available".

### 3. Identify the standards sources

With `Repo context:`, reuse verified runner, layout and applicable rules. Pass step 4 the relevant facts once; do not repeat discovery per axis. Save newly verified rules per `../code-standards/references/repo-context.md`.

Find repo writing standards (`CODING_STANDARDS.md`, `CONTRIBUTING.md`, etc.). For gaps use the bundled [`code-standards`](../code-standards/SKILL.md) catalog. Resolve from `../code-standards/` for step 4:

- `Common/Clean Code.md` — every review.
- `Typescript/Imports.md` and `Typescript/Exports.md` — when the diff touches `.ts` / `.tsx`.
- `Frontend/Accessibility.md` — when the diff touches UI that renders in a browser.

Skip inapplicable files (backend-only: `Common/Clean Code.md` only). If the catalog moved, load `code-standards` by name for its paths.

For **Tests**, locate the test layout, runner and repo test rules (`TESTING.md`, testing section in `CONTRIBUTING.md`, etc.). Fill gaps with [`../code-standards/Testing/Tests.md`](../code-standards/Testing/Tests.md).

**Read what tooling already enforces.** Unless the shared context already verifies the complete applicable list, open the project's lint, format and type-check config (`eslint.config.*`, `.eslintrc*`, `biome.json`, `.prettierrc*`, `tsconfig.json`, `ruff.toml`, `pyproject.toml`, or whatever the repo uses) and list the enabled rules. Only listed rules count as enforced. Report absent config; reviewers then skip nothing for tooling.

### 4. Spawn the reviewers

Use **full** for `--full`, a caller or project requiring isolated reviewers, or a sensitive change (security, permissions, dependencies, data migrations, public contracts or deployment). Otherwise run this once in the checkout against step 1's fixed point. `$SKILL_DIR` is this skill's folder.

```bash
python3 "$SKILL_DIR/scripts/review_layout.py" "<fixed-point>"
```

- `compact`: spawn **one reviewer** for all applicable axes. Combine the briefs below, passing common inputs once. Read the diff once. Return separate Spec, Standards and Tests reports, each under 400 words. Never start additional axis agents.
- `full`, errors or uncertainty: spawn one reviewer per applicable axis in parallel, as isolated sub-agents.

Use the same axis exclusions below in both layouts. Always run step 5 yourself, including source verification, project checks and probes under the same `--caller-tests` rules. Layout never changes the output format or adds text to headless results.

Use `better-code-review.reviewerModel` per `../../foundations/setup/references/config.md` (`''` keeps the session model). From _Default mode_'s read, append the body of `.bosi-skills/better-code-review.md` (`## Guidance`, `## Learnings`, current folder then `$HOME`) verbatim under `Project rules:` to every reviewer prompt. Apply it through step 5. It overrides catalog and smells. No body means no rules.

Give each reviewer the full diff command, commit list and applicable briefs. Limit each axis to **under 400 words**. For Standards and Tests, repo standards override catalog and smells. Repo-documented breaches are hard violations; catalog-only breaches and baseline smells are judgement calls. Cite file, rule and source (repo or catalog) for every violation. Skip findings covered by enabled tooling rules.

**Standards sub-agent prompt** — include step 3's enabled rules and standards sources, absolute paths to applicable `code-standards` files and `./references/smells.md`. Only the Standards reviewer (including compact) reads and applies the baseline; don't paste it. Verify cited smells against their entries in step 5.

> Report every violation by file/hunk as applicable. Distinguish hard violations from judgement calls. Name each smell and quote its hunk.

**Spec sub-agent prompt** — include the spec path or fetched contents.

> Quote the spec line for each missing or partial requirement, unrequested behaviour (scope creep), or apparently implemented but incorrect requirement.

**Tests sub-agent prompt** — include step 3's enabled rules, test standards, layout, runner and absolute path to `../code-standards/Testing/Tests.md`.

> Cite and classify every test violation in the diff and quote the hunk. Read existing tests before marking any `missing test`. For every new or changed source behaviour neither the diff nor existing suite would catch breaking, give the behaviour, `file:line` and `missing test` label.

If the spec is missing, skip the Spec axis and note this in the final report. If the diff touches no test file and changes no behaviour, such as a docs-only change, skip the Tests axis and report "no tests to review".

### 5. Aggregate

Keep `Spec`, `Standards` and `Tests` reports separate, verbatim or lightly cleaned. Summarize counts per axis in one line. Never merge, rerank, pick a winner or repeat worst findings (see _Why three axes_).

Before output, verify personally. Open every cited line, grep quoted standards in their files and read code behind every criterion marked met. Fix citations or cut unverified claims. Per [`../../foundations/epistemic-action/SKILL.md`](../../foundations/epistemic-action/SKILL.md), only runs and source reads count. Tag each finding with its strongest evidence: `ran` over `read` over `no`.

- **Project checks.** At the reviewed commit run project tests, lint and type-check with project scoping for this change. Report diff-caused failures on the relevant axis. Passes settle covered claims. Record unrun commands and reasons in `Not verified`.
- **Probe every `missing test` and tautological test** unless `--caller-tests` applies (see _Caller tests_). Never probe in the user's tree. At the reviewed commit use `git worktree add --detach <scratch>/probe HEAD` outside the repo (`<scratch>`: session scratchpad or `$(mktemp -d)`). Per finding break the named line (invert a condition or return a wrong value), run covering tests, inspect results and restore before the next probe. Green proves the finding (`ran`); red disproves it (cut). If tests can't run there, record the reason under `Not verified`. Finish with `git worktree remove --force <scratch>/probe`.
- **Conditions.** Record each run and probe's SHA and branch in the page footer and headless `Reviewed:` line.

### 6. Render the HTML report

Skip in _Headless_. For `page`, visualization or verbose requests, read and follow `./references/page.md` for steps 6 and 7. Otherwise print in conversation.

## Default mode

Slack links or `--slack` select _Slack_. Explicit request or caller mode overrides settings. Otherwise resolve `better-code-review.defaultMode` per `../../foundations/setup/references/config.md` without opening it: current folder, then `$HOME`, then `conversation` (chat). `page` runs steps 6 and 7; `headless` follows _Headless_.

Look the key up with this command, from the repository under review:

```bash
cat .bosi-skills/better-code-review.md ~/.bosi-skills/better-code-review.md 2>/dev/null
```

Take the first `defaultMode:` line. Never truncate with `head` or `sed -n 1,40p`; guidance or settings may follow.

## Headless

For `--headless`, "headless" or `better-code-review.defaultMode` set to `headless`, read and follow `./references/headless.md`. Never ask or print HTML.

## Caller tests

Use `--caller-tests` with any mode only when the caller (e.g. `code`) writes a failing test for each `missing test` before fixing it. Skip only step 5's missing and tautological test probes. Tag those findings `read` with `Verified: read — caller proves with a failing test`. Keep project checks, source verification and all other `ran` tags. Without the flag, probe normally.

## Slack

Reviews every PR a Slack message links to and posts the result on GitHub. Start
it with `--slack <link>`, or put a `slack.com/archives/...` link in the request,
then read and follow `./references/slack.md`. `better-code-review.reviewMode`
decides there whether a PR's fresh clone installs its dependencies.

## Why three axes

Correct implementation, compliance and regression coverage can fail independently. Separate reports keep a pass on one axis from masking failures on another.
