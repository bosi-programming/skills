# Rules file template

The file the skill writes at `<target>/<rulesFile>`. Keep the headings and the
field names; fill every field.

````markdown
---
type: architecture-rules
target: <path from the repository root, or . for the whole repository>
parent: <path of the repository's rules file, or none>
last-reviewed: <YYYY-MM-DD>
---

# Architecture rules — <target name>

<One line when `parent` is set: "These rules add to <parent>; they do not
repeat it.">

## Map

<What each unit owns, one line each.>

| Unit | Owns | May import |
|---|---|---|
| `src/ui/` | Screens and their state | `src/domain/` |

<Optional: a Mermaid `graph LR` of the allowed directions.>

## Rules

| ID | Rule | Enforced by | Status |
|---|---|---|---|
| AR-BND-01 | `src/domain/` must not import `src/infra/` or `src/ui/` | dependency-cruiser | Active |

### AR-BND-01 — <short title>

- **Rule:** <one sentence with must or must not, naming the paths or kinds of
  file it covers.>
- **Why:** <the reason the person gave.>
- **Applies to:** <globs.>
- **Evidence:** <what the code did when the rule was set: counts and paths, and
  the command or files they came from; or "no code yet".>
- **Exceptions:** <paths allowed to break it, and why; or "None".>
- **Enforced by:** <tool, rule name and config file; or `review`, with why no
  tool can check it.>
- **Status:** <Active | Retired — <reason>>
- **Decided:** <YYYY-MM-DD, by <role>; link to the ADR when there is one.>

## Open questions

- <Question> — <who can answer it>.
````

## Field rules

- One rule per heading. Two musts in one sentence are two rules.
- `Evidence` records the state when the rule was set. It is not updated on
  every run; a new count goes in only when the rule itself changes.
- `Exceptions` lists paths, not kinds of file. An exception with no reason is
  a question, not an exception.
- `Status: Retired` keeps the rule's text so the ID stays readable in old
  reviews and commits.
