---
name: follow-ups
description: "Close what a run left open on a work card (open questions, unfixed quality-gate findings, choices a headless run took alone): fix what it can in the same PR, test first, and put the rest in one follow-up ticket related to the run ticket, searching first so nothing opens twice; list each item in ## Follow-ups. Runs before merge. Use when a run's open items should be fixed or tracked, or to redo this stage."
---

# follow-ups

The stage that keeps a run's loose ends from staying on the card. Once every
other stage has written to the card, and before the person's merge gate, it
reads what the run left open, fixes what it can on the open PR's branch, and
puts the rest in one ticket related to the run ticket.

It runs as a stage on the `feature` and `bug` lines under `assembly-line`,
between `code-docs` and `merge`, and also runs alone. When a driver hands
project rules, paste them word for word under a `Project rules:` line at the
end of the prompt. Prefix each log line `relay:` under `recipe-relay`, `line:`
under `assembly-line`, `unattended:` in a headless run, and `follow-ups:` when
run alone.

## Input

The path to a work card, the markdown file that carries a task from one stage
to the next, shaped `../feature-recipe/references/recipe-card-template.md`.
Its `task` names the run ticket and its `prUrl` the open PR. The stage reads
the card's `## Open Questions`, `## Quality Gate Results` and `## Decisions`,
and the run ticket through the session's tracker tool.

## Output

The same card, with this stage's parts written:

- `## Follow-ups` — one line per open item: the commit that fixed it, or the
  ticket that holds it.
- `## Decisions` — one line for the stage.
- `lastTouched`.

Fixes go to the open PR as new commits. The verdict is `done`, including when
the card holds no open items, or `blocked`. The stage never sets `phase`,
`phasesCompleted` or `status`.

## 1. Read the open items

Read only the card's body after the closing `---` of the frontmatter, and skip
any text inside an HTML comment (`<!-- … -->`). Open items come from three
sources, read in this order:

- `## Open Questions` — each top-level entry, shaped
  `- <id> — <phase>: <question> — options: <…> — recommendation: <…> — answer: <…>`,
  with its indented continuation lines. It is open when no text follows the
  last `answer:`, or when it has no `answer:` at all. Skip entries whose phase
  is `follow-ups`: they are this stage's own stops. Its kind is
  `open-question` and its ref is the entry's id.
- `## Quality Gate Results` — each bullet, at any depth, whose text (after any
  leading `**` or backticks) starts with `Not verified:`, Judgement call or
  Scope creep, in any case, or whose ` — `-separated fields include one equal
  to `medium`, `low`, `moderate` or `minor`. These are the lines `code`,
  `review-fix`, `security-review`, `a11y-check` and `ui-review` write for a
  finding logged and not fixed. A marker followed by `none` (with or without a
  full stop) is not an item, and neither are the `Reviewed:`, `Passed` and
  `Lint` lines. Its kind is `quality-gate` and its ref is the bullet text, its
  first 80 characters, trimmed. Skip, as no one acts on them: `Not verified:`
  lines, a judgement call the line says was kept or left as is, and an
  `inconclusive` verdict.
- `## Decisions` — every line that starts `unattended:`. They make a single
  item, not one per line, since a headless run logs many settled choices. Skip
  lines that start `unattended: follow-ups`: they are this stage's own logs.
  Its kind is `unattended` and its ref is `decisions`.

Two items with the same kind and ref count once.

## 2. Fix in the PR

Only `quality-gate` items get fixed. An `open-question` item waits on a
person's answer and the `unattended` item on a person's review: both go
straight to the ticket.

An item that `## Follow-ups` already lists as `fixed` stays fixed: keep its
line and do not fix it again. This is how a rerun skips the work the first run
did.

With no `prUrl`, a PR that is not open, or a branch this session cannot check
out or push, fix nothing: every item is left over, with that as the reason.

Otherwise check out the PR's branch and take the items in read order. For each
one, read the code it names, then:

1. Write a failing test first where the finding is a behaviour.
2. Make the change, then run the project's scoped tests and lint.
3. When they pass, commit with the run ticket's key in the message. When they
   fail and one more attempt does not make them pass, revert the change and
   leave the item over, with the failure as the reason.

Leave an item over, without touching the code, when its fix:

- is a one-way door: it deletes work written on purpose, as removing a scope
  creep finding does, or changes a schema, a migration or a public contract;
- needs a repo the PR does not change;
- adds behaviour the ticket did not ask for;
- needs a command this session cannot run, as a `Not verified:` item often
  does.

Write the reason down for every item left over. Push the commits once, at the
end, to the open PR, which stays as it was, draft or ready. Never force-push.

## 3. Search the tracker

With no open items, skip to section 5 and write
`- none — no open items on the card`. With every item fixed, skip to section 5
too: there is nothing to track, so the stage needs no tracker and ends `done`.

Before opening anything for the items left over, look for tickets that already
cover them, through the session's tracker tool. With no tracker tool in the
session, or a `task` the tracker cannot read, stop: open nothing, and end
`blocked` as `### Ending a run` says, with `runStatus: blocked`.

1. This stage's own ticket: a ticket already related to the run ticket whose
   body ends with `Source: <run ticket> — follow-ups`. This is how a rerun
   finds the ticket the first run opened. A tracker that rewrites the run
   ticket's id on save, as Linear turns `BOS-184` into an issue mention, still
   matches: read the mention as the id it names before comparing the line.
2. For each item left over, a search of the run ticket's team by the item's
   words, where a result's title or body covers the same question or finding.
   The stage judges it and writes the reason on the item's line. A matched item
   stays out of this stage's own ticket.

A canceled, duplicate or done ticket never counts as matched. A tracker call
that fails stops the stage `blocked` the same way.

## 4. Open one ticket and link

Every item left over and not matched goes into one ticket. With none, open
nothing.

When section 3 found this stage's own ticket, replace its body with the items
as they stand now. That ticket is the one exception to the rule below. Else
open one ticket in the run ticket's team and project, or in its team alone
when the run ticket has no project. Leave it in the team's default state, with
no assignee, label or priority.

- Title: `follow-up: what the <run ticket> run left open`.
- Body, in order: the attribution line from
  `../../foundations/summarize-llm-response/SKILL.md`;
  `Left open by the <run ticket> run.`; a `## Items` heading with one line per
  item, `- [ ] <kind> <ref> — <item> — <why not fixed>`, the item's text as it
  stands on the card (for the `unattended` item, each `unattended:` line as an
  indented bullet under it); and, as the last line,
  `Source: <run ticket> — follow-ups`. For example:
  `Source: BOS-184 — follow-ups`.

Link the ticket and each matched ticket to the run ticket as related, unless
that link already exists. Never edit, never close and never comment on any
other ticket that already exists: adding the related link is the only change
the stage makes to it.

## 5. Write the follow-ups

Write `## Follow-ups` on the card, one line per item in read order:

- `- <kind> <ref> — fixed — <commit>` for an item section 2 fixed.
- `- <kind> <ref> — <ticket> <url> — <opened | updated | matched> — <why not fixed>`
  for the rest. An item matched by the team search adds `; matches: <reason>`.

With no open items, the section holds one line,
`- none — no open items on the card`. A rerun replaces the section whole. A
card made before the template had the section has no `## Follow-ups`: the
stage adds the heading right after `## PR`.

Log `<prefix> follow-ups — <f> fixed, <n> left open, ticket <ticket | none>`
to `## Decisions`, update `lastTouched` and end `done`.

## Headless

In a headless run (`../feature-recipe/references/headless.md`, which the driver already loaded):

- Prefix each log line `unattended:`.
- The stage asks nothing: section 2's fix-or-leave call and section 3's match
  judgement are taken, and their reasons written on the line.
- It never force-pushes, never deletes work written on purpose and never
  changes a draft PR's state.
- With items left over, no tracker tool, an unreadable `task` or a failed
  tracker call stops the run with `runStatus: blocked`.

### Ending a run

On a stop:

1. Keep in `## Follow-ups` the `fixed` lines and the line of a ticket opened
   before the failure, so a rerun skips them.
2. Write
   `- q<n> — follow-ups: <what failed> — options: rerun once the tracker is reachable | open the ticket by hand — recommendation: rerun once the tracker is reachable — answer:`
   to `## Open Questions`, with the next free `q<n>`.
3. Set `runStatus: blocked` and `runQuestion` to that id. Leave `runNext`,
   `phase` and `phasesCompleted` alone.
4. Log `<prefix> follow-ups blocked — <reason>` to `## Decisions` and end
   `blocked`.

## Stage rules

A `Stage rules:` line in your prompt means a driver already read them: follow
those and read nothing more. Run alone, run
`cat .bosi-skills/follow-ups.md ~/.bosi-skills/follow-ups.md 2>/dev/null` before step one
and follow its body, `## Guidance` and `## Learnings`, as
`../../foundations/setup/references/config.md` says. They beat this skill's
defaults, never its stop conditions. Paste them under a `Stage rules:` line at
the end of every sub-agent prompt you write.
