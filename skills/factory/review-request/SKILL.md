---
name: review-request
description: "Request human review of open PRs. Check CI, notify the review channel and tag the appropriate groups."
---

# review-request

The review request step for a parent and its sub-issues, or one ticket, run once
the PRs are ready for review. Run alone or on a line, including parent lines via `open-restaurant` and `assembly-line`. Prefix each log line
`restaurant:` under `open-restaurant`, `unattended:` in a headless run,
`review-request:` when run alone.

## Input

Provide a card path. Work card format:
`../feature-recipe/references/recipe-card-template.md`. Its `task` names the
parent, or the one ticket. The sub-issues and each one's PR come from the
session's tracker tool, and one ticket's PR is the card's `prUrl`. Service card (`../open-restaurant/SKILL.md`): `parent` names the
parent and `## Sub-issues` gives each row's `PR`. `<parent>` is the identifier
as the card writes it; with one ticket it is the ticket.

With no card, neither `task` nor `parent`, or no open PR at all (no PR in
`## Sub-issues`, no `prUrl`, none on the tracker), stop, write nothing else, set
`runStatus: blocked` and log it. There is no verdict.

## Output

Update the same card:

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

The driver already loaded `../feature-recipe/references/headless.md`:

- Prefix each log line `unattended:`. Never wait for input.
- It never merges, never edits a PR's code, never marks a PR ready or draft,
  and never moves a tracker state.

### Ending a run

On bad input, make section `## Input`'s writes, leave `runNext`, `phase` and
`phasesCompleted` alone, and log the stop to `## Decisions`. A `skipped` verdict
is not a stop.

## Stage rules

Follow the prompt's `Stage rules:` without rereading. Otherwise, before step one,
run `cat .bosi-skills/review-request.md ~/.bosi-skills/review-request.md 2>/dev/null`
and apply `## Guidance` and `## Learnings` per `../../foundations/setup/references/config.md`.
These rules override defaults, not stop conditions. Append them under `Stage rules:`
to every sub-agent prompt.
