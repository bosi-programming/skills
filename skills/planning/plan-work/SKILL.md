---
name: plan-work
description: Plan a feature into tracker tickets (project, milestones, issues and sub- issues, or one ticket), checked against a planning standard and a lint and written after approval; or review planned tickets and change nothing. Works with any tracker. Use to plan or break down a feature, write or reformat a ticket, or check tickets.

argument-hint: "[plan|review] <feature, spec, link, or ticket/project>"

---

# Plan Work

Goal: tickets a builder, human or agent, can pick up and finish with no
follow-up questions. The rules for a good ticket live in the standard
(`./references/standard.md`, or the team's own). This file says only what to do
in which order. Where the two disagree, follow the standard and tell the user
this file needs fixing.

Letters A to H name sections of the bundled standard. With a team standard,
cite its own section names instead.

## Settings

Resolve each key as `../../foundations/setup/references/config.md` says, without
opening that file: `cat .bosi-skills/plan-work.md ~/.bosi-skills/plan-work.md 2>/dev/null`,
current folder first, then `$HOME`, then the default:

- `plan-work.standard`: path, URL or `owner/repo@ref:path` of the team's
  standard. Default `''` means `./references/standard.md`.
- `plan-work.lint`: the command that lints a plan. Default `''` means the
  bundled lint for the bundled standard, and no lint for a team standard.
- `plan-work.team`: the tracker team or project for new tickets. Default `''`
  means ask.
- `plan-work.labels`: tracker label names by kind or area. Default `{}` means
  no labels.
- `plan-work.repos`: the repos this work can touch. Default `[]` means read
  them off the sources.
- `plan-work.featureFlags`: `true` ships each new Feature behind a flag (F).
  Default `false`.
- `plan-work.flagEngine`: the flag tool to name (F). Default `''`.
- `plan-work.design`: `required` or `optional`. Default `required`. With
  `optional`, a screen change may carry `- No design: <why>` (B).
- `plan-work.defaultMeasure`: a product signal the whole project shares. Default
  `''`. A Feature with no signal of its own may use it (B).
- `plan-work.role`: `engineer` or `other`. Default `''` means ask at the end.

The body of `.bosi-skills/plan-work.md` (`## Guidance`, `## Learnings`) holds
team rules. Treat them as part of the standard.

## Pick a mode

`plan` or `review` as the first word decides. Otherwise read the request:
build, split, write or rework tickets is **plan** (one ticket is a small plan);
audit, check or "is this OK" is **review**, which reads only. If it could be
either ("look at ABC-12"), ask.

When the size the user named (ticket or project) disagrees with G, say so
before you go on.

## Load the standard first

Read the whole standard before you plan or judge: the bundled file, the path,
the URL, or for `owner/repo@ref:path`
`gh api repos/<owner>/<repo>/contents/<path>?ref=<ref> --jq .content | base64 -d`.
Note its source and ref for the report. If it fails to load, report the error
and stop: rules from memory only look compliant.

## Checks

The same list serves a draft and tickets already saved. Cite the letter with
every result.

1. Size and split: G, D.
2. Kind and its block: C.
3. Body headings, each filled from a source: B, with nothing from H left.
4. Criteria format and tags: A.
5. Every line of E the change triggers.
6. Flags: F.
7. `blocked by` links, no loops: D.
8. Team rules from `.bosi-skills/plan-work.md`.

**Lint.** For the bundled standard, put the whole plan in one JSON file and
run the bundled lint. `$SKILL_DIR` is this `SKILL.md`'s folder:

```bash
python3 "$SKILL_DIR/scripts/check_plan.py" [--feature-flags] [--design-optional] plan.json
```

Pass `--feature-flags` only when `plan-work.featureFlags` is `true`. Pass
`--design-optional` only when `plan-work.design` is `optional`. The JSON
is `{"issues": [...]}`: per top-level ticket `identifier`, `title`,
`description` (full Markdown), `blockedBy` (other top-level tickets) and
`children`; each child has `identifier`, `title`, `description` and
`blockedBy` (siblings only). Before the tracker has ids, use `NEW-1`, `NEW-2`.
Output is `{ready, gaps: [{issue, rule, message}]}`; exit `0` ready, `1` gaps,
`2` broken input. For a team standard, run `plan-work.lint`, or write
`Lint: not run (team standard, no lint set)`.

A clean lint is not a clean plan: most checks are yours.

## Plan

### 1. Understand

Read every source end to end before you think about shape: the request and
earlier choices in this session, linked specs, designs and threads, the ticket
being reworked with its comments, and the repo's docs and code on the default
branch. A source you can't open becomes a question, marked unread.

For screen work, open the files that will change and list each state they can
show; A and B say what each one needs. Never point at a design frame you
haven't opened.

Search the tracker and docs for the same work. If some exists, show the
matches with links and how much they cover, and let the user choose: plan
fresh, rework them, or review them first.

Write nothing a source doesn't back (stories, criteria, payloads, links,
metrics, flag names, customers). Each hole is a question.

### 2. Shape

Settle in order: ticket or project (G), milestones (G), split (D, with
`plan-work.repos`), kind of each piece (C), flags (F), extra work (E),
`blocked by` links. A Design ticket needs its frontend ticket: search the
tracker for it before planning a new one. If you can't tell whether two pieces
share state, ask.

Give each choice a one-line reason with its letter. For a project, or more
than five items, show the tree and reasons and wait for a yes before writing
bodies.

### 3. Draft

Fill each item from the B templates, with its C block. Open every body with
the line Planned with `plan-work`. above `## What`. Mark each missing fact
`[[gap Qn: what is missing]]` and add `Qn` to the questions. Run the checks,
then the lint, and fix what they flag; what needs a source becomes a question
naming the item and rule.

### 4. Show

Then wait:

1. **Tree:** each item with title, kind, labels (`plan-work.labels`),
   `blocked by` and its reasons.
2. **Bodies:** write every body, in full and exactly as it will be saved,
   to one Markdown file, `plan-bodies.md`, next to `plan.json` in the session's
   scratch or temp folder. Give each item one section with its title, kind,
   labels and `blocked by`, then its body with every heading. Give the person
   the file's full absolute path in the reply instead of pasting the bodies.
   When reworking, tag each item new, changed or unchanged in the file, and
   show a diff for each changed one. The person approves what they read in
   that file.
3. **Questions:** numbered, one fact each, tied to its item.
4. **Rules used:** the standard and ref, and the lint result or why it did not
   run.

Nothing is saved before approval. An item with a `[[gap …]]` is never saved,
even on request.

### 5. Save

Use the session's tracker tool and `plan-work.team` (empty: ask). Save every
body with the line Planned with `plan-work`. under the attribution line, above
`## What`. Map
sub-issues, milestones and `blocked by` to what the tracker has, show that map
in step 4, and ask when nothing fits. Save in this order:

1. Resolve each `plan-work.labels` name to its id. If one doesn't resolve,
   stop and say so.
2. Project, then milestones in shipping order.
3. Tickets, then sub-issues.
4. `blocked by` links.

When reworking, change only what was approved. If the tool replaces all labels
at once, add and remove one at a time. Delete or cancel nothing; suggest it.

### 6. Check what landed

Fetch every saved item back, build the lint JSON from what the tracker returns,
and run the lint. List every gap with item and rule before calling the plan
ready. Reply with a link per item, laid out as the tree, and what was not saved
and why.

### 7. Hand off

`plan-assembly-line` picks the skills that build each ticket. It writes them
where `assembly-line.lineDestination` (`ticket`) says: a ticket comment, or for
`file` the file `assembly-line.lineFile` names
(`{cardsDir}/{ticket}.line.json`); both are read as
`../../foundations/setup/references/config.md` says. Offer both, recommend the
setting's value, and pass the choice on.

- `role: engineer`: run `plan-assembly-line` on the new tickets.
- `role: other`: stop; an engineer still has to pick the line.
- no role: ask once.

If `plan-assembly-line` isn't installed, say so and stop.

## Review

Reads only. Write nothing to the tracker, not even a comment, unless the user
asks after the report.

1. **Read** everything first: for a ticket, its sub-issues, labels, links both
   ways, comments, project and milestone; for a project, its description,
   milestones and every item. Use as few calls as the tool allows. Some
   problems only show across items.
2. **Judge** each item in its role (ticket with sub-issues, ticket built
   directly, sub-issue), as saved, with the checks and the lint. What the
   tracker doesn't record is unknown and gets a question.
3. **Report** with `./references/review-report.md`, to the letter. Each
   finding ends with a **Proposed change** holding the exact text to save; a
   missing fact points to its question.

For fixes, switch to plan mode with the report as the source; step 4's
approval still applies.

## Output

Pass drafts and reports through `summarize-llm-response` when the session has
it. Write bodies plainly: short sentences, active voice.
