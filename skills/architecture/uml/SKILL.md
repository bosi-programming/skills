---
name: uml
description: "Draw editable PlantUML diagrams from code or descriptions: class, sequence, state, activity, ER, component, deployment or package. Use for /uml."
---

# UML

Write one PlantUML source per diagram and a manifest, `uml.json`. The LLM
never writes HTML: the script themes, renders and serves the page.

## Settings

Resolve these keys as `../../foundations/setup/references/config.md` says, without
opening that file: `cat .bosi-skills/uml.md ~/.bosi-skills/uml.md 2>/dev/null`,
current folder first, then `$HOME`, then the default:

- `uml.outputDir`, default `docs/uml`. Folder, relative to the project root,
  for the `.puml` files and `uml.json`.
- `uml.plantumlJar`, default `''`. Path to the PlantUML jar. Empty means the
  cache folder the script reports as `jarCachePath`.
- `uml.plantumlServer`, default `local`. `local` renders through the jar and
  Java. A URL renders through that PlantUML server instead, with no Java.
- `uml.idleMinutes`, default `30`. Minutes with no request before the page
  server stops itself.

Pass them to the script as flags on every call. `$SKILL_DIR` below is the
folder this file sits in.

## What the person can ask

- `/uml`: reverse-engineer the current repo.
- `/uml src/orders`: only that path.
- `/uml an order service where carts become orders`: draw from the
  description.
- `--diagrams=class,state`: only those types, from `class`, `sequence`,
  `state`, `profile`, `composite`, `component`, `deployment`, `object`,
  `package`, `activity` and `er`. With no flag, all eleven.
- `--regenerate`: write new sources even when some are on disk.

## Run it

1. Check the invocation. Pass the output folder before `--` and the person's
   words, unchanged, after it:

   ```bash
   node "$SKILL_DIR/scripts/uml.mjs" check --output-dir docs/uml -- --diagrams=class,state src/orders
   ```

   JSON gives `mode` (`repo`, `path` or `description`), `target`, page-ordered
   `diagrams`, `regenerate`, `sources` (`reuse` or `write`) and `reason` for
   writing. On non-zero exit (unknown flag/type or missing path), show the
   error and stop immediately.

2. Check what is on disk and on this machine:

   ```bash
   node "$SKILL_DIR/scripts/uml.mjs" status --output-dir docs/uml --jar '' --server local
   ```

   It prints JSON with `manifest` (`ok`, `missing` or `unreadable`),
   `manifestError`, `java`, `dot`, `layout`, `jar` and `jarCachePath`.

3. Follow step 1's `sources`:
   - `reuse`: `manifest` is `ok`, types and target match `uml.json` and no
     `--regenerate`. Report reuse and skip to step 6.
   - `write`: quote `reason` before replacing sources (regeneration,
     `missing` or `unreadable` manifest with error, changed types or target).

4. Read the code or description and **Rules** below. For each type in `diagrams`
   in order, follow the selection guide and read and follow its reference on notation
   and anti-patterns. Without evidence set `noBasis` and write no file.
   Otherwise write `<type>.puml` in the output folder between `@startuml`
   and `@enduml`.

   Follow `./references/manifest.md` to write `uml.json`. For code use `origin`
   `code` and `source` path (`.` for repo); for text use `origin` `description`
   and `source` verbatim.

5. Before serving, reread each written or edited `.puml` against **Rules**. Fix every
   violation and ensure `omitted` accounts for all cuts.

6. In local mode (`uml.plantumlServer` is `local`):
   - `java` is `false`: stop. Tell the person that rendering needs a Java
     runtime, and that they can install one or set `uml.plantumlServer` to the
     URL of a PlantUML server. Never install Java yourself.
   - `jar` is `null`: offer to download the PlantUML jar from the PlantUML
     GitHub releases to `jarCachePath` (or to `uml.plantumlJar` when set).
     Download only after the person says yes. On a no, stop and tell them to
     download it by hand and set `uml.plantumlJar` to its path.

     ```bash
     node "$SKILL_DIR/scripts/uml.mjs" download-jar --jar ''
     ```

   - `layout` is `smetana`: Graphviz `dot` is missing, so PlantUML uses its
     built-in layout. The page shows a warning; mention it once.

7. Serve the page:

   ```bash
   node "$SKILL_DIR/scripts/uml.mjs" serve --output-dir docs/uml --jar '' --server local --idle-minutes 30
   ```

   Pass on all three lines: URL, PID and stop command. The server runs in the
   background on `127.0.0.1` at a free port, opens the browser and stops after
   `uml.idleMinutes` idle.

8. If a browser tool is available, open the URL, inspect every section and fix
   overlaps or illegibility before handoff. Otherwise skip.

Page edits save to `.puml` and redraw 600 ms after typing stops. Parse errors
still save, showing the error over the dimmed last good drawing. Each save
updates count warnings above 15 arrows or 12 elements.

## Changing diagrams

When the person asks you to change a diagram:

1. Gather every change they want first. If they named only one, ask once
   whether there is more.
2. Make all the changes in one pass, then run the checks in step 5 again.
3. List the changes you made, one line each.

The running page does not reread files it has already drawn: stop the server
with the command `serve` printed and run step 7 again.

## Diagram selection guide

The page always shows the selected types in this order. For each, draw it when
the source gives a basis, and otherwise set `noBasis` to one sentence on what
is missing. Use-case diagrams are not offered.

### Class

The central domain types, their key members and how they relate. Basis: any
code with classes, interfaces, types or structs; any description that names
things and what they hold. Leave out helpers and framework glue.
`./references/class.md`.

### Sequence

One flow over time. Pick the flow most work passes through, or the one that
touches the most classes, and say which and why in `why`. Basis: a call path
between two or more parts. `./references/sequence.md`.

### State

The lifecycle of one entity. Pick the one with a status field, a state enum or
guarded transitions, and say which and why in `why`. Basis: an entity with
more than two states. `./references/state.md`.

### Profile

Stereotypes the system adds on top of UML. Basis: decorators, annotations,
marker interfaces or framework base classes the system's own classes use.
Most repos have none: then give the no-basis note. `./references/profile.md`.

### Composite structure

The inside of one class or component: parts, ports, connectors. Basis: a
class or module that builds and wires its own collaborators.
`./references/composite.md`.

### Component

Services, modules or libraries and the interfaces between them. Basis: more
than one deployable or separately built unit, or clear module boundaries.
`./references/component.md`.

### Deployment

Where the software runs. Basis: Dockerfiles, compose files, Kubernetes
manifests, Terraform, deploy steps in CI or serverless config. Never guess
infrastructure from the language. `./references/deployment.md`.

### Object

A snapshot of instances and their values. Basis: fixtures, seed data, test
builders or examples. Never make values up. `./references/object.md`.

### Package

How the code is grouped and which groups depend on which. Basis: more than
one folder, module or namespace with imports between them.
`./references/package.md`.

### Activity

Show one flow with branches, loops, parallel steps or multiple actors. Pick
the richest and explain the choice in `why`. For straight calls alone, use
sequence and give activity a no-basis note. `./references/activity.md`.

### Entity-relationship

The tables or persisted entities, their keys and columns, and how many rows
match on each side. Not UML: it uses crow's-foot notation. Basis: migrations,
SQL DDL, or ORM entities and models (`@Entity`, `@Table`, TypeORM, Sequelize,
Prisma schemas). Never invent a column; use entity and column names as
written. A repo with no persistence has no basis. `./references/er.md`.

## Rules

- Use the names the code uses, as written.
- One flow per sequence diagram and per activity diagram, and one entity per
  state diagram.
- The ER diagram holds only entities and columns the schema declares, named
  as written.
- Limit each diagram to about 15 arrows and 12 elements. Keep design-critical
  elements and arrows; record cuts in `omitted`. One arrow per package or
  component pair regardless of import count. Exclude barrels and re-exports
  like `index`. Skip redundant kind labels such as `<<import>>`.
- Put diagram-wide notes (e.g. cycles) in `legend bottom` ... `endlegend`,
  never floating in the body.
- Keep curves: no `linetype`, `skinparam linetype ortho` or `polyline`.
- A description is the only source in description mode: draw only what it
  states or clearly implies, and give the no-basis note for the rest.
- Diagram text only in `.puml`: no `skinparam`, `!theme` or colours. The script
  supplies the dark theme, accents, element and arrow colours, group and
  legend styles and spacing at render time.
