---
name: recipe-relay
description: "Run the feature recipe hands-off in this session. Delegate stages, take recommended decisions and fix review findings without routine prompts."
---

# Recipe Relay

Orchestrate `../feature-recipe/` here without editing its files. Workers take each checkpoint's recommendation.

Read `.bosi-skills/recipe-relay.md` (current folder, else `$HOME`) per `../../foundations/setup/references/config.md`. Append its body (`## Guidance`, `## Learnings`) verbatim under `Project rules:` to every worker prompt, including section 5. These override phase defaults, never section 4 stops. No body means no rules.

## 1. Start or resume

Follow `../feature-recipe/phases/phase-0-start.md` in this session, not
through a sub-agent, as an interactive invocation: take the task from what
the user already said, and don't write `runMode: headless` to the card. To
route, this session reads only the card's frontmatter; the units read the rest.

Take tracker tasks before the first unit. Skip on resume if `relay: started` exists:

- Move the task to `recipe-relay.startState` (default `In Progress`) unless empty or already there or later.
- Assign the runner (`me` in Linear) only if unassigned.
- Log `relay: started <state>, assigned <person>` to `## Decisions`, including skips or failures and reasons. Continue on failure.

When the run resumes with a person's answer to an open question, log it word
for word as `relay: answer <id>: <answer>` to `## Decisions` before the next
unit starts.

## 2. Run one unit per sub-agent

Use a fresh private scratch directory outside checkouts per ticket and session. Pass `Repo context: <absolute dir>` to `plan-code`, `test`, `code`, `refactor` and `review-fix` (groups, parallel writers and reruns included). Instruct each worker once, substituting the absolute path of `../../quality/code-standards/scripts/repo_context.py`:

> From each affected package root run `python3 <script> <dir>` before discovery and after config edits. Use `facts` as hints and `verified` as shared conventions, never as check results or commands to run blindly. Discover gaps normally.

Route by card `phase` / `runNext`, accepting legacy filenames:

- **Design unit.** Run `evaluate-ticket` (`../evaluate-ticket/SKILL.md`, `phase-1-reading-the-recipe.md`) and `plan-code` (`../plan-code/SKILL.md`, `phase-2-mise-en-place.md`) together from the named stage through `plan-code`'s `## Interfaces`.
- `test`, `code`, `phase-3-cooking.md` or `phase-4-tasting.md`: run `test` (`../test/SKILL.md`) and `code` (`../code/SKILL.md`) per _Cooking in parallel_, then _UI review_. Completed `code` or `tasting` leads to Plating.
- `refactor` (`../refactor/SKILL.md`) runs alone on `recipe-relay.codingModel` after `review-fix` only, every time in section 5, never after Cooking. Resume this unit for `runNext` of `refactor`.
- Plating: `prepare-pr` (`../prepare-pr/SKILL.md`, `phase-5-plating.md`). Documentation: `code-docs` (`../code-docs/SKILL.md`, `phase-6-documentation.md`). Run each alone on `recipe-relay.routineModel` per `../../foundations/setup/references/config.md` (default `''` keeps session model).

Before spawning for `refactor` or `code-docs`, follow `../assembly-line/references/preflight.md` for that unit. An inline result finishes the unit here under the same rules, including section 5's CI wait after refactor.

Otherwise spawn one `general-purpose` sub-agent per unit with a prompt to this effect:

> Run `{phase file(s)}` on the card at `{card path}`. Take each phase's `## Headless` checkpoint recommendations. Log to `## Decisions` with `relay:` instead of `unattended:`. Do not read `../feature-recipe/references/headless.md` or set `runMode`. Return after closing this unit's final phase (frontmatter and one `## Decisions` line), ignoring further chaining.
>
> Never merge, delete intentional work, force-push, rewrite history, run irreversible migrations or change credentials or production. For these or questions without reasonable defaults, stop. Record id, question, options and recommendation in `## Open Questions`. Set `runStatus` to `needs-input` for one-way doors or `blocked` for external dependencies, `runQuestion` to the id. Preserve `runNext`, `phase` and `phasesCompleted`. Log the stop to `## Decisions`. Return at most 100 words on decisions; keep details on the card.
>
> Auto gates: on

Before each unit read each phase file's `.bosi-skills/<stage>.md` via `cat .bosi-skills/<stage>.md ~/.bosi-skills/<stage>.md 2>/dev/null`. Append the body (`## Guidance`, `## Learnings`) verbatim under `Stage rules:` after `Project rules:`. For multiple stages use one `<stage>:` heading each. Give the test writer `test` rules and the code writer and fix agent `code` rules. Priority: section 4 stops, project rules, stage rules, defaults. No body means no stage rules.

End every unit and section 5 review prompt with `Auto gates: on`. No opt-out.

- Plating unit: open and leave the PR ready for review, never as a draft. This overrides all draft rules including deferred CI and Headless. Skip Plating's section 2 and skip Plating's section 5: the unit returns once the PR is open without waiting for CI. On opening move the source tracker task to `recipe-relay.reviewState` (default `In Review`, empty skips).
- Documentation: move any source tracker task to `recipe-relay.doneState` (default `Done`, empty skips).

### Cooking in parallel

On entering or resuming Cooking, follow `./references/parallel.md` with `recipe-relay.codingModel` (default `''`).

### UI review

Only if the Solution changes a browser surface, read `./references/ui-review.md` before prompting the fix agent or resuming UI review. Otherwise skip review and log why to `## Decisions` as `relay:`.

## 3. Move to the next unit

Ignore phase menus. Report each unit's result and next phase in one line and start it immediately. After `prepare-pr` returns with a PR open, run section 5 before `code-docs`. Hold `code-docs` if `prepare-pr` stopped on a pending chunk.

## 4. Stop conditions

Stop only after `code-docs` returns and section 5 is done, or on `runStatus: blocked` / `needs-input`, never at unit boundaries. After section 6 and section 7, report the open question to the user in chat. Reinvoke with the answer to resume through Phase 0.

## 5. Review and fix

When `prepare-pr` returns with a PR open, start this section at once, whatever the card's `status` or `runStatus`, and
with a chunked delivery, for each chunk's PR as it opens. Do not wait for
`code-docs` or for `runStatus: terminal`. If the run stopped on `blocked` /
`needs-input` instead, skip this section.

Load, read completely and execute `../../quality/review-fix/SKILL.md` on the card, handing it the project rules above, the body of `.bosi-skills/review-fix.md` as its `Stage rules:`, and the line `Auto gates: on`, which goes at the end of each sub-agent prompt it writes.

Once `review-fix` returns, run the refactor unit on the PR's branch before
`code-docs` starts. It pushes its commits to the open PR.

After `refactor` returns, one sub-agent waits for CI on the PR and fixes it
as `prepare-pr`'s section 5 says (`../prepare-pr/SKILL.md`), taking each fix
without asking, and promotes nothing.
`code-docs` starts once CI is green or the sub-agent stops on a fix that needs
a person.

## 6. Close down

Handle stalls during execution per `../assembly-line/references/stalls.md` using `relay:`.

At every stop (end, `blocked`, `needs-input` or gate), before reporting:

1. Stop each outstanding sub-agent and background shell this run started, including screenshot servers and watchers (`TaskStop` by id in Claude Code; runtime equivalent elsewhere).
2. Stop any owned process still running by noted port or pid. Leave others alone.
3. Log `relay: closed down <n> agents, <n> shells` to `## Decisions`. Include ids of anything that wouldn't stop there and in chat.

## 7. Learnings

After section 6, before the report in chat, look for learnings in
`## Decisions`, only after the last `relay: learnings checked` line, or from
the top when there is none:

- a unit that stopped `blocked` or `needs-input` for a reason a rule would
  have prevented;
- each `relay: answer` line: a person who corrected or redirected the run;
- each finding `review-fix` fixed: code a stage wrote that a rule would have
  got right the first time.

A learning is a rule that would have prevented one of these. Write each one
to `## Learnings` of the `.bosi-skills/` file of the skill whose behaviour it
changes, as `## Writing a learning` in
`../../foundations/setup/references/config.md` says: read the file first, one
line per learning, never the frontmatter or `## Guidance`. Log
`relay: learning <file> <rule>` to `## Decisions` for each, and name each in
the report. Then log `relay: learnings checked`, even when it writes nothing,
so a resumed run does not read the same lines again.

End with one **Next for the factory** line: the learning or skill fix that would have saved most this run, or `none`.
