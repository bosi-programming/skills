---
name: setup
description: "Write or change the settings folder (.bosi-skills/, one file per skill) holding the defaults these skills read: where files go, run modes, gates, repo maps, states and models. Use when the user wants these defaults set or changed, says \"setup\", or asks where a skill saves files. Also moves an old .bosi-skills.md into the folder."
---

Writes `.bosi-skills/`, the folder the other skills here read their defaults
from, one file per skill. `./references/config.md` is the contract: where the
folder lives, how a skill looks a key up, how guidance and learnings sit in
each file, and every key with its default. Read it first.

## 1. Pick the folder

Ask where the settings go:

- `~/.bosi-skills/`, for every project. Recommended for a first setup.
- `./.bosi-skills/` in the current folder, for this project only. Each
  setting falls back on its own, so this folder only needs the keys that
  differ.

Read the files in both folders if they exist, and note which one sets each key
today.

When an old single file, `.bosi-skills.md`, sits beside the chosen folder, the
skills no longer read it. Offer to split it first; with a yes, run
`$SKILL_DIR/scripts/split-config.py`, where `$SKILL_DIR` is this skill's folder:

```bash
python3 "$SKILL_DIR/scripts/split-config.py" ~/.bosi-skills.md ~/.bosi-skills
```

It writes one file per group and per body section, prints each file, and
writes nothing when a file it would write already exists; then show the
clash and ask. When `.bosi-skills.md` is a symlink, split the file it points
to into a folder beside it, and link each new file into the chosen folder. Ask
before deleting the old file. Then carry on with the folder.

## 2. Ask for every setting at once

Ask all the questions in one numbered list. For each, show the value in force
today and where it comes from (this file, the other file, or the default), give
the options, and say which one you recommend and why in one line. The keys are
the ones in `./references/config.md`:

1. Folder for `work-summary` notes.
2. Fixed frontmatter keys `work-summary` adds to every note, or none.
3. Values `work-summary` tags a session against, or none. Take them as the
   user gives them: pasted, or a link to read them from. Quote each value's own
   wording in `text`, do not paraphrase it, and put the link in
   `valuesSource`.
4. Any tagging guidance for `work-summary`, which goes in `## Guidance` of
   `work-summary.md`.
5. `week-summary`:
   a. Folder for weekly reviews.
   b. Folder of session notes to read, if not `work-summary`'s.
   c. GitHub login and email, if not the ones `gh` and `git` report.
   d. How a review cites a session note.
   e. Day the week starts on.
   f. Skill the Weekly Update prose goes through, or none.
   g. Logical symbols in the terse sections: yes or no.
   h. Heading of the values section.
   i. Brag file to draft the Weekly Update's last answer from, or none.
   j. Any guidance for `## Guidance` of `week-summary.md`.
6. Folder for recipe cards.
7. `feature-recipe`:
   a. Default mode: `regular` or `headless`.
   b. Run `work-summary` when a recipe ends: yes or no.
   c. Where feature docs go, ask each time, or `none` to never write docs.
   d. Model for the `recipe-relay` sub-agents that write tests and code, or
      the one the relay runs on.
   e. Model for the `recipe-relay` UI reviewer, or the one the relay runs on.
   f. Model for the `recipe-relay` Plating and Documentation units and the
      sub-agent that runs its closing review, or the one the relay runs on.
   g. State the relay moves a task to when it takes it, or `In Progress`;
      the state it moves it to once its PR opens, or `In Review`; and
      the state it moves it to when Documentation closes it, or `Done`.
   h. Any rules for `## Guidance` of `recipe-relay.md`, which belongs in the
      project's own folder while the project lasts.
   i. Model for the `assembly-line` test writers, code writers and fix agent,
      or the one the line runs on.
   j. Model for the `assembly-line` UI reviewer, or the one the line runs on.
   k. Model for the `assembly-line` `prepare-pr` and `code-docs` stages and
      the closing review, or the one the line runs on; and model for every
      other stage sub-agent and together group, or the one the line runs on.
   l. State the line moves a ticket to when it takes it, or `In Progress`;
      the state it moves it to once its PR opens, or `In Review`; and
      the state it moves it to once `merge` merges it, or `Done`.
   m. File the line appends its run log to, or `~/.bosi-skills/runs.jsonl`.
   n. Where a planned line is saved: `ticket` (a comment) or `file` (a
      local file), and the file's path, or `{cardsDir}/{ticket}.line.json`.
   o. Save every line `plan-assembly-line` validates without waiting for
      approval: yes or no (`autoApprove`, default no).
   p. How a line delivers: `pr` (open a PR, then merge) or `main` (commit
      straight to the default branch, no PR) (`delivery`, default `pr`).
8. `better-code-review`:
   a. Default mode: `conversation`, `page` or `headless`.
   b. Model for the three review sub-agents, or the one the review runs on.
   c. For PRs taken from Slack, `fast`, which skips installing dependencies,
      or `slow`, which installs them so the project's checks run.
   d. Any rules for `## Guidance` of `better-code-review.md`.
9. `ship-pr`:
    a. Title format: `type(scope): subject [KEY]` or `[KEY] type(scope): subject`.
    b. Pause for approval before push and PR: yes or no.
    c. Open PRs as drafts: yes or no.
    d. Commands to run before each commit, or none.
    e. MCP server that reads tickets, or none.
    f. Any guidance for `## Guidance` of `ship-pr.md`.
10. `uml`:
    a. Folder for the UML sources and `uml.json`.
    b. Path to the PlantUML jar, or the cache folder.
    c. Render with the local jar, or the URL of a PlantUML server.
    d. Minutes with no request before the page server stops.
11. Folder that holds one folder per project, where
    `non-functional-requirements` writes each project's `nfr.md`.
12. `open-restaurant`:
    a. Map from sub-issue label to repo folder, or take the repo from the
       sub-issue's text.
    b. State a sub-issue moves to once its PR opens, or `In Review`; none skips the move.
    c. State for merged sub-issues and a fully proved parent.
    d. Name of the QA env, with `{parent}` for the parent identifier.
    e. Chat channel for the review request, or none.
    f. Models for the readiness judge, the QA agent and the QA fix agent, or
       the one the session runs on.
    g. `autoGates`: whether each human gate takes its own recommendation,
       `merge` included, or waits for a person. Default waits.
    h. Any team steps for `## Guidance` of `open-restaurant.md`.
13. `pause-work`:
    a. Tool the paused-work task goes to, such as `Todoist`, `Linear` or
       `gh`, or ask each time.
    b. Project, list or team in that tool, or its inbox.
    c. Due date.
    d. Labels, or none.
14. `weekly-planning`:
    a. Where the week plan goes: a folder, a tool such as `Todoist` or
       `Notion`, or print it.
    b. Tool and filter the tickets come from, or the session's tracker.
    c. Work hours of each day.
    d. Hours one estimate point stands for.
    e. Most tickets in progress at once.
15. `plan-work`:
    a. The team's planning standard (a path, a URL or `owner/repo@ref:path`),
       or the bundled one.
    b. Command that lints a plan against that standard, or the bundled lint.
    c. Tracker team or project new tickets go in, or ask each time.
    d. Map from Kind or area to tracker label names, or no labels.
    e. Repos the work may touch, or take them from the sources.
    f. Put every new Feature behind a feature flag: yes or no.
    g. The flag tool, such as a flag service or an env var, or ask.
    h. Whether a screen change must have a design: `required`, or
       `optional` (a `No design` line is allowed).
    i. A product signal the whole project shares, used when a Feature has
       none of its own, or none.
    j. Role: `engineer` hands the tickets to `plan-assembly-line` when
       planning ends, `other` stops there, or ask each time.
    k. Any team rules for `## Guidance` of `plan-work.md`.
16. `a11y-check`:
    a. The command that starts the app, or none.
    b. The URL the app answers on, or none.
17. File name, relative to the folder a rule set covers, where
    `architecture-rules` writes the architecture and design rules.

An answer of "keep" or no answer leaves that key as it is.

## 3. Write it

Write only the files of groups the user changed. Start a new file from its
template in `./assets/bosi-skills/`, or from the file as it stands when it
exists. Change only the keys the user answered; keep every other key, and keep
`## Guidance` and `## Learnings` word for word except for guidance the user
gave.

In a project folder, leave out keys that match what `$HOME` or the default
already gives, so each project file shows only what it changes.

For a project folder, check whether the project's `.gitignore` covers
`.bosi-skills/` and tell the user either way. Ask before adding it there.

## 4. Confirm

Read the files back and show the settings now in force for this folder: each
key, its value, and the file it comes from.
