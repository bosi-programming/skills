---
name: open-restaurant
description: "Deliver a parent issue, epic or story across repos with one PR per sub-issue. Use for “open the restaurant”."
---

# Open Restaurant

This session never cooks a sub-issue itself. It runs the parent's line through
`../assembly-line/SKILL.md`, and at the line's `{"group": "sub-issues"}` step
runs each sub-issue through its own line, in background sub-agents. The state
of the whole order lives in the service card, never in a sub-issue's card.

The run never merges without a human unless auto gates are on, and opens every
PR ready for review, never as a draft.

## Settings

Read `.bosi-skills/open-restaurant.md` without opening `../../foundations/setup/references/config.md`:
`cat .bosi-skills/open-restaurant.md ~/.bosi-skills/open-restaurant.md 2>/dev/null`, the current folder
first, then `$HOME`, then the default. The stages read the keys they need;
this skill reads the rest:

- `open-restaurant.repoByLabel` — map from a sub-issue label to the folder of
  the repo it works in. Default `{}`: take the repo from the sub-issue's own
  text.
- `assembly-line.startState` — tracker state the parent and each sub-issue
  move to when they start, read from `.bosi-skills/assembly-line.md` the same
  way. Default `In Progress`; `''` means no move.
- `open-restaurant.implementedState` — tracker state a sub-issue moves to once
  its PR is open. Default `In Review`; `''` means no move.
- `open-restaurant.doneState` — state a merged sub-issue, and a parent with no
  open criterion, moves to (through `merge`). Default `Done`.
- `open-restaurant.envName` — name of the QA env; `{parent}` stands for the
  parent identifier in lower case. Default `{parent}`.
- `open-restaurant.reviewChannel` — chat channel the review request goes to.
  Default `''`: no request.
- `open-restaurant.judgeModel` — model for the readiness judge (run through `judge`)
  and the contract (run through `contract`). Default `''`: the model this session runs on.
- `open-restaurant.qaModel` — model for the QA agent. Default `''`.
- `open-restaurant.fixModel` — model for the QA fix agent. Default `''`.
- `open-restaurant.autoGates` — `true` makes each human gate take its own
  recommendation, `merge` included. Default `false`.

### Auto gates

Resolve the mode once, at the start of the run: the `--auto` or `--no-auto`
argument when given, else `open-restaurant.autoGates`, else `false`. Write it
to the service card as `autoGates: true|false`, and log
`restaurant: auto gates on|off`. A resume reads `autoGates` from the card and
ignores the key and the argument.

Pass `--auto` or `--no-auto` to `../assembly-line/SKILL.md` for every line, the
parent's and each sub-issue's, so no line takes its own default. When on, the
gate stages (`merge`, `research`, `design-gate`, `qa`) take their own
recommendation as their `## Auto gates` section says, and log
`restaurant: auto-gate: <stage> <gate> took <choice>`.

Auto gates do not cover the `gate: unfinished` park in section 6, `blocked` or
`needs-input`: each still stops the run.

The body of `.bosi-skills/open-restaurant.md`, its `## Guidance` and
`## Learnings`, is guidance this skill follows on top of its own rules. Where
this file says "the command the guidance names", look there; it may name:

- **workspace** — how the user makes the repo checkouts, and what to do after
  a lockfile changes;
- **readiness standard** and **readiness lint** — the issue standard the gate
  holds the parent to, and a command that checks it;
- **bug marker** — how the tracker marks a bug sub-issue;
- **repos out of scope** — repos this skill must not work in;
- **QA scope**, **QA skill**, **QA env** and **QA checks** — which criteria
  the parent QA proves, the skill the QA agent follows, how to bring the env
  up and down, and the commands that check the QA's own output;
- **fix check** — a command that confirms a fix landed;
- **review ready** and **review groups** — how to wait for checks once PRs are
  ready, and how to map the team to the review groups to tag.

## 1. Take the order

1. The input is one parent issue: a key or a link. Read it, its comments and
   every sub-issue: labels, state, the branch name the tracker gives, every
   blocks / blocked-by relation, and the line comment (the last comment whose
   json block has `"format"` of `assembly-line/1`). An issue with no
   sub-issues runs alone through `../assembly-line/SKILL.md`, as one ticket.
2. Stop before any card exists, with `runStatus: needs-input` and naming
   `plan-assembly-line`, when the parent or any sub-issue has no line comment,
   when a line fails `validate-line.py` (in `../assembly-line/scripts/`; write
   each line to `{scratch}` and run it on that file), or when the parent's
   line holds no `{"group": "sub-issues"}`. A line with `from` is read through
   the validator's `"line"`: the group check and each card's stages use that
   expanded line.
3. The session runs from a folder that holds one checkout per repo, as
   `./<repo>/`. Never create or remove a checkout or a git worktree; no
   `git worktree` anywhere. Map each sub-issue to its one repo: a repo its
   text names wins, else its label through `open-restaurant.repoByLabel`. A
   sub-issue with no repo, or with more than one, gets a `## Blocked <id>`
   comment naming why. One in a repo the guidance lists as out of scope stops
   the run with `runStatus: needs-input`. If a checkout is missing, stop and
   print the command the guidance's workspace entry names for making it.
4. Open the service card at `{cardsDir}/{parent-slug}.service.md`, where
   `{cardsDir}` is `feature-recipe.cardsDir`. If one exists, resume it, as
   section 7 says. Only for a new card, copy the fenced template in
   `./references/service-card.md`.

   The stages add their own sections, such as `## Contract`, `## QA` and
   `## Merge`. Log every choice this skill takes alone to `## Decisions` as
   `restaurant:`.

## 2. Run the parent's line

Follow `../assembly-line/SKILL.md` on the service card: its sections 1, 3, 4, 5
and 6, with these overrides:

- Its section 2 does not apply: the service card is the card. Still take the
  parent as that section says, with `assembly-line.startState`, before the
  first step, and log `restaurant: started <state>, assigned <person>` to
  `## Decisions`; a resume skips it when a `restaurant: started` line exists.
- The `{"group": "sub-issues"}` step does not stop the read. The group step
  runs this skill's sections 3 to 6.
- Run only the stages the parent's line names, in its order. A parent line
  without `contract` leaves no `## Contract` on the service card; section 3
  then writes no `## Parent contract` and section 5 does no early unblock.
- Log prefix: `restaurant:` in place of `line:`. Each stage still sees its own
  `restaurant:` mode, so `qa` runs its own fix rounds and human gate.
- Log each finished step as `restaurant: step <n>/<total> <stage> <verdict>`.
- A return whose `to` stage is not on the parent's line counts as its limit
  used: `past` decides. So `qa` `fail` to `code` goes past, and `merge`
  `threads-open` to `review-fix` stays at the merge gate with the open
  threads listed.
- `merge` has `gate: human`, so the run stops with `runStatus: gate`, unless
  `autoGates` is true and its `## Auto gates` section lets it go on. On
  approval, `merge` runs in this session with `open-restaurant.doneState` in
  place of `assembly-line.doneState`. On `merged`, delete each local
  `integration/<parent>` branch and set `stage: closed`.

## 3. Seat the cards

At `{"group": "sub-issues"}` only, follow `./references/sub-issues.md` sections 3 and 4.

## 4. Cook the cards

Resume inside the group with that same reference. Never merge a sub-issue independently.

## 5. Early unblock

When a sub-issue is blocked by one in another repo and the service card has a
`## Contract`, start it early on the blocker's interfaces: read and follow
`./references/early-unblock.md`. With no `## Contract`, the dependent waits
for the blocker's card to finish.

## 6. Close the cards

Once no card can start or move:

1. **Unfinished park.** If any row is not `done`, write a park summary: each
   unfinished sub-issue, with the reason quoted from its latest `## Blocked`
   comment. Set `runStatus: gate`, `gate: unfinished`, and stop for the user.
   On approve, go on to the next step of the parent's line with the branches
   as they are; on cancel, leave the parent for a later run.
2. **Interfaces check.** Compare each producer's final `## Interfaces` with
   every note it sent. A mismatch nobody handled stops the run with
   `runStatus: needs-input`, naming both cards.
3. When every row is `done` and no mismatch stands, the group ends and the
   run goes on to the next step of the parent's line.

## 7. Stops and resume

The run stops only at a gate (with `runStatus: gate`), at `blocked`, at
`needs-input`, or at the end; a gate that auto gates took is no stop. On a
stop, write `stage`, `runStatus` and `gate` to the service card, run section
9, then report the question or the gate in chat. Re-invoking this skill on the
same parent reads the service card and goes on after its last
`restaurant: step` line, as `../assembly-line/SKILL.md` section 6 says: a gate
with the user's answer in chat continues past it; each sub-issue card resumes
through its own line.

## 8. Report

In short bullets: each sub-issue with its PR and status; the unblock notes
and any shape change after a handoff; each QA round's verdict; what proof
leaves open; every `restaurant:` choice worth a look; the gate or question the
run stopped at. End with one **Next for the factory** line for the whole run,
picked from the ones each line's report gave.

## 9. Close down

While the run goes on, handle a stalled stage as
`../assembly-line/references/stalls.md` says, with the prefix `restaurant:`.

At every stop, before the chat report, end every sub-agent and background
shell this run started (`TaskStop` in Claude Code), a dev server brought up
for screenshots included, and any process still running on a port or pid it
noted. Leave alone what it did not start. If the QA env
`open-restaurant.envName` names is still up, tear it down as the QA env entry
says. Log `restaurant: closed down <n> agents, <n> shells` to `## Decisions`, naming
anything that would not stop, and put it in the chat report too.
