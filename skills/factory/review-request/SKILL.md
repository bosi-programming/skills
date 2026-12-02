---
name: review-request
description: Once PRs are ready, wait on their checks, post one message naming every PR to the review channel the settings name, tag the review groups and attach the link; red checks, a timeout or no channel skip it and say why. Use to request review for open PRs, or to redo this step on a card.
---

# review-request

The review request step for a parent and its sub-issues, or one ticket, run once
the PRs are ready for review. It is a stage on a line, a parent's line included, which `open-restaurant` runs through `assembly-line`, and it also runs alone. Prefix each log line
`restaurant:` under `open-restaurant`, `unattended:` in a headless run,
`review-request:` when run alone.

## Input

The path to a card. A work card is the markdown file that carries a task from
one stage to the next; its shape is
`../feature-recipe/references/recipe-card-template.md`, and its `task` names the
parent, or the one ticket. The sub-issues and each one's PR come from the
session's tracker tool, and one ticket's PR is the card's `prUrl`. A service
card is the one `../open-restaurant/SKILL.md` opens; its `parent` names the
parent and `## Sub-issues` gives each row's `PR`. `<parent>` is the identifier
as the card writes it; with one ticket it is the ticket.

With no card, neither `task` nor `parent`, or no open PR at all (no PR in
`## Sub-issues`, no `prUrl`, none on the tracker), stop, write nothing else, set
`runStatus: blocked` and log it. There is no verdict.

## Output

The same card, with this stage's parts written:

- `## Review Request` — the verdict, each PR with its check state, the message
  link, any unmapped team and the skip reason; made when missing.
- `## Decisions` — the verdict line.
- `runStatus` — `blocked` on bad input, untouched otherwise.
- `lastTouched`.

The stage also posts one chat message and attaches its link on the tracker. The
verdict is `requested` or `skipped` with the reason. The stage leaves `phase`,
`phasesCompleted`, `gate` and `stage` as they are.

## Settings

Resolve the key as `../../foundations/setup/references/config.md` describes, without opening
it: `cat .bosi-skills/open-restaurant.md ~/.bosi-skills/open-restaurant.md 2>/dev/null`, the
current folder first, then `$HOME`, then the default:

- `open-restaurant.reviewChannel` — the chat channel the request goes to.
  Default `''`: no request.

Guidance comes from the body of `.bosi-skills/open-restaurant.md`, its `## Guidance` and `## Learnings`,: its
review ready and review groups entries. The body of
`.bosi-skills/review-request.md` adds to it once that file exists.

## 1. Open PRs

List the open PRs: each row's `PR` in `## Sub-issues`, the card's `prUrl` with
one ticket, else the sub-issues' PRs on the tracker. A closed or merged PR is
left out. A row with no PR is named `no PR` in `## Review Request`.

## 2. Checks

Wait for each PR's checks the way the guidance's review ready entry says;
without one, `gh pr checks <pr> --watch`, with a timeout only when the entry
names one. A PR with no checks reported counts as green. All green goes on to
section 3. Any red, or a timeout, skips the request: verdict `skipped`, with a
reason naming each such PR and its state; go to section 4 with no link.

## 3. Request

When `open-restaurant.reviewChannel` is empty, verdict `skipped`, reason
`no channel`. Otherwise post one message there through the session's chat tool,
naming every PR, tagging the review groups the guidance's review groups entry
maps from the team. Never guess a group: an unmapped team gets no tag and a line
in `## Review Request`. Read the message back; one that did not land is retried
once. No chat tool, or a post still missing: verdict `skipped` with the reason.
A chat failure does not stop the run.

## 4. Link

Write `## Review Request` to the card: the verdict, each PR and its check state,
the message link, unmapped teams, the skip reason. On `requested`, attach the
message link through the session's tracker tool to the parent, or to the one
ticket.

## 5. Done

Log the verdict to `## Decisions`, update `lastTouched`, and end `requested` or
`skipped`.

## Headless

In a headless run (`../feature-recipe/references/headless.md`, which the driver already loaded):

- Prefix each log line `unattended:`. Nothing in it waits on a person.
- It never merges, never edits a PR's code, never marks a PR ready or draft,
  and never moves a tracker state.

### Ending a run

On bad input, make section `## Input`'s writes, leave `runNext`, `phase` and
`phasesCompleted` alone, and log the stop to `## Decisions`. A `skipped` verdict
is not a stop.

## Stage rules

A `Stage rules:` line in your prompt means a driver already read them: follow
those and read nothing more. Run alone, run
`cat .bosi-skills/review-request.md ~/.bosi-skills/review-request.md 2>/dev/null` before step one
and follow its body, `## Guidance` and `## Learnings`, as
`../../foundations/setup/references/config.md` says. They beat this skill's
defaults, never its stop conditions. Paste them under a `Stage rules:` line at
the end of every sub-agent prompt you write.
