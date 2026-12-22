---
name: proof
description: "After QA, post acceptance criteria, verdicts and evidence as Proof comments on each PR and the parent ticket."
---

# proof

The proof step for a parent and its sub-issues, or one ticket, run after `qa`.
Run alone or on a line, including parent lines via `open-restaurant` and `assembly-line`.
Prefix each log line `restaurant:` under `open-restaurant`, `unattended:` in a
headless run, `proof:` when run alone.

## Input

Provide a card path. Work card format:
`../feature-recipe/references/recipe-card-template.md`. Its `task` names the
parent, or the one ticket. The sub-issues and each one's PR come from the
session's tracker tool, and one ticket's PR is the card's `prUrl`. Service card (`../open-restaurant/SKILL.md`): `parent` names the
parent and `## Sub-issues` gives each row's `PR` and `card`. Either card may
hold the `## QA` section `../qa/SKILL.md` writes. `<parent>` is the identifier
as the card writes it; with one ticket it is the ticket.

With no card, neither `task` nor `parent`, or no PR at all (no PR in
`## Sub-issues`, no `prUrl`, none on the tracker), stop, write nothing else, set
`runStatus: blocked` and log it. There is no verdict.

## Output

Update the same card:

- `## Proof` — the link of each comment posted, PR and parent; made when
  missing.
- `## Decisions` — the verdict line.
- `## Open Questions` — `p1` when a post does not land.
- `runStatus` — `blocked` on bad input or `p1`, untouched otherwise.
- `runQuestion` — `p1`, only where the card has the field.
- `lastTouched`.

The stage also posts `## Proof` on each PR and one `## Proof <parent>` comment
on the parent. The verdict is `done` or `blocked`. The stage leaves `phase`,
`phasesCompleted` and `stage` as they are.

## Settings

No key. Guidance comes from the body of `.bosi-skills/open-restaurant.md`, its `## Guidance` and `## Learnings`,
found as `../../foundations/setup/references/config.md` describes (current folder first, then
`$HOME`), and from the body of `.bosi-skills/proof.md` once that file exists.

## 1. Criteria

For each sub-issue (or the one ticket), list the criteria it owns, from the
tracker, and the parent's criteria. Each criterion's verdict and evidence come
from `proof/<issue>/<n>/verdict.json` under `./qa-proof/<parent>/` when QA
proved it; else from that sub-issue's card (the row's `card`, or this card with
one ticket), its `## Quality Gate Results`; else `not proved`. A manual
criterion stays pending with its owner and does not count as met. No `## QA` is
not bad input.

## 2. Proof on each PR

Write `## Proof` on each sub-issue's PR: the criteria it owns, each with its
verdict and evidence. Write the body to a file and post with
`gh pr comment <pr> --body-file <file>`. A re-run posts a new comment: the
latest `## Proof` comment wins. A sub-issue with no PR gets no PR comment and is
listed as `no PR` in section 3.

## 3. Proof on the parent

Write one `## Proof <parent>` comment on the parent through the session's
tracker tool: one entry per parent criterion with its evidence uploaded to the
tracker and linked, then a `### Sub-issues` list with each PR and how many of
its criteria are met. A row with no PR is listed as `no PR`.

## 4. Check the posts

Read back each post (`gh pr view <pr> --json comments`, and the parent's
comments through the tracker tool). A post that did not land is retried once.
Still missing: write `p1` to `## Open Questions`
(`- p1 — proof: <post> did not land on <target> — options: retry | post by hand — recommendation: retry — answer:`),
set `runStatus: blocked` and `runQuestion` to `p1` where the card has the field,
log verdict `blocked`, update `lastTouched`, and end `blocked`.

## 5. Done

Write each comment's link to the card's `## Proof`, log verdict `done` to
`## Decisions`, update `lastTouched`, and end `done`.

## Headless

The driver already loaded `../feature-recipe/references/headless.md`:

- Prefix each log line `unattended:`. Never wait for input.
- A post that does not land is a stop with `runStatus: blocked`, never answered
  on a person's behalf.
- It never merges, never edits a PR's code, and never moves a tracker state.

### Ending a run

On `p1`, make section 4's writes, leave `runNext`, `phase` and `phasesCompleted`
alone, and log the stop to `## Decisions`.

## Stage rules

Follow the prompt's `Stage rules:` without rereading. Otherwise, before step one,
run `cat .bosi-skills/proof.md ~/.bosi-skills/proof.md 2>/dev/null`
and apply `## Guidance` and `## Learnings` per `../../foundations/setup/references/config.md`.
These rules override defaults, not stop conditions. Append them under `Stage rules:`
to every sub-agent prompt.
