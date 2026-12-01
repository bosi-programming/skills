---
name: architecture-rules
description: Define or update the architecture and design rules of a repository, or of one app or library inside it. Reads what the code already does, measures which folders import which, asks the person to decide each rule with a recommendation, and writes the rules to ARCHITECTURE.md with how each one is enforced. Use when someone wants to set, write down, agree on or revise the architecture rules, layers, module boundaries, dependency direction or design conventions of a repo, app or package, or says "architecture rules".
---

# Architecture rules

The person decides the rules. This skill brings the evidence, asks the
questions and writes down the answers, in a file that people, review tools and
LLM agents all read before they change the structure of the code.

## Settings

Read this key as `../../foundations/setup/references/config.md` describes:

- `architecture-rules.rulesFile`, default `ARCHITECTURE.md`. File name,
  relative to the root of the repo, app or library the rules cover.

## What the person can ask

- `/architecture-rules`: rules for the current repository.
- `/architecture-rules apps/web`: rules for one app or library.
- `/architecture-rules libs/core BND,API`: only those areas, by the
  codes in `./references/areas.md`.

When the rules file already exists, the run updates it. Nobody needs to name
a mode.

## Ground rule

Every rule in the file comes from one of two places: a decision the person
made in this run, or a rule already written in the repo that the person kept.
The skill never writes a rule the person did not confirm.

What the code does today is evidence. An observation is not a rule: 40 files
that call the database from a controller may be a pattern the team wants, or
debt it wants gone. Show the count, ask, and write what the person says.

Every number and path in the file comes from a file read or a command run in
this run. Follow `../../foundations/epistemic-action/SKILL.md`: when you are
about to write "the services usually", go and count them.

## 1. Pick the target

The target is the folder the rules cover: the repository root, or one app or
library inside it.

Look for signs of a monorepo: `workspaces` in `package.json`,
`pnpm-workspace.yaml`, `nx.json`, `turbo.json`, `lerna.json`, `go.work`, a
`[workspace]` table in `Cargo.toml`, `settings.gradle` with several
`include` lines, or a `.sln` with several projects. In a monorepo where the
person named no folder, list the apps and libraries and ask whether the rules
are for the whole repository or for one of them.

The rules file is `<target>/<rulesFile>`. Rules for the whole repository cover
how apps and libraries relate. Rules for one library cover its insides. When
both exist, read the repository's file first. A library's rule may narrow a
repository rule but never contradict it; a conflict goes to the person as a
question. The library's file names the repository's file in one line and does
not copy its rules.

## 2. Read what is written

Before reading code, read what the team already wrote down:

- `<target>/<rulesFile>`. When it exists, this run is in update mode: keep
  what holds, and ask about what the code or the person now contradicts.
- Architecture decision records: `docs/adr/`, `doc/adr/`, `docs/decisions/`,
  `adr/`, or the folder the README points at.
- `AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md`, `README.md`,
  `.github/copilot-instructions.md`, `.cursor/rules/`.
- Lint and build config that already holds structure rules: boundary or
  restricted-import rules in the ESLint config, `.dependency-cruiser.*`,
  `@nx/enforce-module-boundaries` tags, `.importlinter` or `[tool.importlinter]`,
  ArchUnit tests, `depguard` in `.golangci.yml`, `CODEOWNERS`.
- The NFR doc, when the `non-functional-requirements` skill wrote one, and
  any UML sources: an NFR target often forces a structure rule.

Each written rule becomes a candidate, with its source. Where a document and
the code disagree, that becomes a question for step 4.

## 3. Survey the code

Start with the folders and who imports whom. `$SKILL_DIR` is the folder this
file sits in:

```bash
python3 "$SKILL_DIR/scripts/import-graph.py" <target> --depth 1
```

It prints JSON: the units (folders at that depth), each edge between two units
with a count and up to three `file:line` examples, and the cycles. Use
`--depth 2` when the units sit one level down, as in `src/<unit>`. Pass
`--alias @/=src` once per path alias the project defines in `tsconfig.json`
`paths` or the bundler config, with the path relative to the target. Pass
`--exclude generated,fixtures` for folders that are not source. The script
reads JavaScript, TypeScript and Python. For other languages, read the import
lines with Grep and build the same table by hand.

Then walk `./references/areas.md`. For each area that applies, read what it
says to look at. Read at least three files of each kind (three controllers,
three components, three repositories), and count across the target with Grep
when a pattern is easy to match. Write each finding as an observation:

- what the code does, in one line;
- how many places follow it, and how many do not, with paths;
- where the count came from: the command, or the files read.

On a large target, survey the areas in parallel read-only sub-agents, one per
area, each returning observations in that shape.

## 4. Decide, area by area

First show the map: the units, what each one seems to own, the edges with
their counts, and the cycles. Ask the person whether the units are the right
ones. A wrong cut makes every rule after it wrong.

Then take one area at a time from `./references/areas.md`. Skip an area with
nothing to decide, and say why in one line. For each area, ask all its
questions in one message, as a numbered list. Each question:

- states the observation it rests on, with the count and two or three paths;
- gives the options as bullets, which always include making what the code
  does today the rule, setting a rule the code does not meet yet, and no rule;
- says which option you recommend and why, in one line, from the evidence.

Ask at most five questions in one message. A rule the code does not meet yet
is allowed: its breaches today become its exceptions, listed by path.

A rule must be one a reviewer can point at a line and say broken or kept. "Keep
modules small" is not one; "`domain/` must not import from `infra/` or `ui/`"
is. When an answer comes back vague, propose a sharper wording and ask once
more.

Leave out what other tools already hold: formatting, lint rules already
enabled, and the house coding standards that `code-standards` catalogs. These
rules are about structure and design.

## 5. Write the rules

Write `<target>/<rulesFile>` in the shape `./references/rules-template.md`
gives, with the Write tool. Each rule gets an ID, `AR-<AREA>-<NN>`, from the
area codes in `./references/areas.md`.

In update mode:

- keep every ID, and never renumber; a new rule takes the next free number in
  its area;
- a dropped rule stays, with `Status: Retired — <reason>`, so its ID is never
  reused;
- bump `last-reviewed` to today.

Questions the person left open go to `## Open questions`, each with who can
answer it. They never become rules by default.

## 6. Plan the enforcement

For each rule, find a tool that can check it, from
`./references/enforcement.md`. Prefer a tool the project already has
installed and configured; a new dev dependency needs the person's approval.
Before writing config for a tool, read its docs for the version the project
has, since option names change between versions.

Show the plan as a table: rule, tool, the config to add, the file it goes in.
Write the config only for the rows the person approves. Then run the tool and
count the breaches. Each breach either becomes an exception on its rule, by
path, or goes to `## Open questions` as work to do; the person picks.

A rule no tool can check is enforced by `review`. `better-code-review` treats
a rule the repository documents as a hard violation, so writing it down is
what makes review hold it. Say so in the rule's `Enforced by` field.

## 7. Point readers at the file

Agents read `AGENTS.md` or `CLAUDE.md`, not every file in the repo. When the
target or the repository root has one of those files and it does not name the
rules file, offer to add this line:

```markdown
Read `<target>/<rulesFile>` before you add a folder, move code between folders or add a dependency between them.
```

Add it only when the person approves. When the repository has neither file,
say so in the report and add nothing.

## 8. Check and report

Before you call the file done, check:

- [ ] The file is at `<target>/<rulesFile>` and its frontmatter has every
      field the template lists, with no placeholder left.
- [ ] Every rule was confirmed by the person in this run, or was already
      written in the repo and kept.
- [ ] Every rule is one sentence with must or must not, and names the paths or
      kinds of file it covers.
- [ ] Every rule has a why, an evidence line with a count or the words "no
      code yet", its exceptions or "None", and an `Enforced by`.
- [ ] Every count and path in the file came from a command run or a file read
      in this run.
- [ ] Every ID is unique and follows `AR-<AREA>-<NN>`. In update mode no ID
      changed and no retired ID came back.
- [ ] A library's file contradicts no rule in the repository's file.
- [ ] Every tool config written was approved, and the tool ran after it.

Then report to the person:

- the path of the file;
- the rules table;
- the areas skipped, each with its reason;
- the exceptions, as a count per rule;
- the enforcement added, and the rows proposed but not approved;
- the open questions, each with who can answer it.
