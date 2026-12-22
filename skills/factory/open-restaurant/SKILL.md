---
name: open-restaurant
description: "Deliver a parent issue, epic or story across repos with one PR per sub-issue. Use for “open the restaurant”."
---

# Open Restaurant

Run the parent through `../assembly-line/SKILL.md`. At `{"group": "sub-issues"}` delegate each sub-issue's line to background agents; never implement it here. Keep overall state only on the service card.

The run never merges without a human unless auto gates are on. Open every PR ready for review, never as a draft.

## Settings

Read `.bosi-skills/open-restaurant.md` without opening `../../foundations/setup/references/config.md`:
`cat .bosi-skills/open-restaurant.md ~/.bosi-skills/open-restaurant.md 2>/dev/null`, the current folder
first, then `$HOME`, then the default. The stages read the keys they need;
this skill reads the rest:

- `open-restaurant.repoByLabel` (`{}`): sub-issue label to repo folder; prefer issue text.
- `assembly-line.startState` (`In Progress`): parent and sub-issue start state. Read `.bosi-skills/assembly-line.md` the same way. `''` skips.
- `open-restaurant.implementedState` (`In Review`): sub-issue state on PR opening. `''` skips.
- `open-restaurant.doneState` (`Done`): `merge` target state for merged sub-issues and parents without open criteria.
- `open-restaurant.envName` (`{parent}`): QA environment; substitute lowercase parent id for `{parent}`.
- `open-restaurant.reviewChannel` (`''`): review chat channel; empty skips requests.
- `open-restaurant.judgeModel` (`''`): `judge` readiness and `contract` model; empty keeps session model.
- `open-restaurant.qaModel` (`''`): QA agent model.
- `open-restaurant.fixModel` (`''`): QA fix agent model.
- `open-restaurant.autoGates` (default `false`): `true` takes gate recommendations including `merge`.

### Auto gates

At start use `--auto` / `--no-auto`, else `open-restaurant.autoGates`, else `false`. Save `autoGates: true|false` on the service card and log `restaurant: auto gates on|off`. Resume solely from the card's `autoGates`.

Pass the resolved flag to `../assembly-line/SKILL.md` for every parent and sub-issue line. When enabled, `merge`, `research`, `design-gate` and `qa` take their recommendations per `## Auto gates`. Log `restaurant: auto-gate: <stage> <gate> took <choice>`.

Auto gates do not cover the `gate: unfinished` park in section 6, `blocked` or
`needs-input`: each still stops the run.

Also follow `.bosi-skills/open-restaurant.md` (`## Guidance`, `## Learnings`) for project instructions and commands:

- **workspace**: checkout setup and post-lockfile steps;
- **readiness standard** and **readiness lint**: parent criteria and check command;
- **bug marker** and **repos out of scope**: tracker bug labels or markers and excluded repos;
- **QA scope**, **QA skill**, **QA env**, **QA checks**: parent criteria, agent skill, environment setup/teardown and output checks;
- **fix check**: command confirming a landed fix;
- **review ready** and **review groups**: waiting for ready PR checks and team-to-group tags.

## 1. Take the order

1. Given a parent key or link, read the issue, comments and all sub-issues: labels, state, tracker branch names, blocks/blocked-by relations and latest comment with JSON `"format"` of `assembly-line/1`. Without sub-issues, run one ticket via `../assembly-line/SKILL.md`.
2. Before creating cards, save each line to `{scratch}` and run `validate-line.py` from `../assembly-line/scripts/` on it. For `from`, use expanded `"line"` for group checks and card stages. If any line comment is missing, validation fails or the parent line holds no `{"group": "sub-issues"}`, stop with `runStatus: needs-input` and name `plan-assembly-line`.
3. Use existing `./<repo>/` checkouts. Never create or remove checkouts or worktrees; no `git worktree` anywhere. Map each sub-issue to one repo by text, else label via `open-restaurant.repoByLabel`. For zero or multiple matches post a `## Blocked <id>` comment explaining why. Out-of-scope repos stop the run with `runStatus: needs-input`. For missing checkouts stop and print the guidance's workspace creation command.
4. Open `{cardsDir}/{parent-slug}.service.md` (`{cardsDir}` = `feature-recipe.cardsDir`). Resume existing cards per section 7. Only for new cards copy the fenced template from `./references/service-card.md`. Stages add their own sections (`## Contract`, `## QA`, `## Merge`). Log every autonomous choice to `## Decisions` as `restaurant:`.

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

Stop only at untaken gates (`runStatus: gate`), `blocked`, `needs-input` or end. Save `stage`, `runStatus` and `gate` on the service card, run section 9, then report the question or gate in chat.

For the same parent, read the service card and resume after the last `restaurant: step` per `../assembly-line/SKILL.md` section 6. Continue past gates answered in chat; resume sub-issues through their own lines.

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
