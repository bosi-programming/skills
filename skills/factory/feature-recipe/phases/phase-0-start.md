# Phase 0 — Start / Resume

This phase is the entry gate, not a work phase. It doesn't produce anything
worth a session break, so unlike every phase after it, it does **not** end
with the New session / Continue menu — it routes straight into whichever phase
file comes next and that phase's own ending is where the user gets asked.

## Settings

Resolve two keys from the settings folder as
`../../../foundations/setup/references/config.md` describes, without opening that file:
`cat .bosi-skills/feature-recipe.md ~/.bosi-skills/feature-recipe.md 2>/dev/null`, current
folder first, then `$HOME`, then the default:

- `feature-recipe.cardsDir` — {cardRoot}, where recipe cards live. Default
  `./recipes`.
- `feature-recipe.defaultMode` — the mode when the invocation names none:
  `regular` or `headless`. Default `regular`.

The invocation wins over the file. `--headless` or "headless" makes a headless
run; "regular" or "interactive" makes a regular one, as does a driver that runs
this as an interactive invocation. Only when the invocation names no mode does
`feature-recipe.defaultMode` decide. Every "headless invocation" below means
the mode this resolves to.

## 0. Headless invocations

If the invocation is headless, no human is in the loop and nothing may be
asked of one. Read `../references/headless.md` — it is the
contract — then:

- Take the task from the invocation text instead of asking what it is, and take
  `{cardRoot}` from the settings instead of asking where cards go. If the chosen
  directory needs a `.gitignore` entry and no `.gitignore` exists yet, create
  one rather than asking — it's a local, easily-reverted edit, not a decision
  worth a stop. Log all three to `## Decisions` prefixed `driver:`.
- Write `runMode: headless` to the card's frontmatter. A phase resumed in a
  fresh context reads the mode from there, since the flag does not survive the
  reset.
- Route normally, same as an interactive invocation — a fresh card enters at
  `evaluate-ticket` — and write the run record as you go: `runStatus: running`
  and `runNext` set to the phase you hand off to. In a headless run Phase 0
  asks nothing.
- When a card is resumed with `runStatus: needs-input` or `blocked`, route to
  `runNext` rather than to the phase after `phase` — the phase that stopped has
  not completed. Read the `## Open Questions` entry `runQuestion` names first.
  If the invocation or the card now holds its answer, log the answer to
  `## Decisions` prefixed `driver:`, mark the entry answered, clear
  `runQuestion`, set `runStatus: running`, and route as below. If it is
  still unanswered, stop again: leave the record as it is and report the
  question. A `runNext` of `evaluate-ticket` or of the old
  `phase-1-reading-the-recipe.md` routes to `../../evaluate-ticket/SKILL.md`.
  A `runNext` of `plan-code` or of the old `phase-2-mise-en-place.md` routes
  to `../../plan-code/SKILL.md`.
  A `runNext` of `test` routes to `../../test/SKILL.md`. A `runNext` of
  `phase-3-cooking.md` routes to `../../test/SKILL.md` when `test` is not in
  `phasesCompleted`, as on a card written before `test` existed; otherwise to
  `../../code/SKILL.md`. A `runNext` of `code` or of the old
  `phase-4-tasting.md` routes to `../../code/SKILL.md`.
  A `runNext` of `refactor` routes to `../../refactor/SKILL.md`.
  A `runNext` of `prepare-pr` or of the old `phase-5-plating.md` routes to
  `../../prepare-pr/SKILL.md`.
  A `runNext` of `code-docs` or of the old `phase-6-documentation.md` routes
  to `../../code-docs/SKILL.md`.

## 1. Find an existing recipe card

Look for `{cardRoot}/*.md` at the project root. If the task the user named
matches one of these cards (by its `task` frontmatter field or an obvious
name match), that's the card to resume.

If `{cardRoot}` doesn't exist or has nothing matching, do one broader pass
before concluding there's no prior work: search the project for markdown
files carrying a `phasesCompleted:` frontmatter key (a card may have been
placed somewhere other than the default). If one turns up for a different
task, note where it lives — that's the answer to "where do recipe cards go
in this project" for step 3, without asking again.

## 2. Resume, if found

Read the matched card's frontmatter (`phase`, `phasesCompleted`, `status`,
`prUrl`, `runMode`) and its `## Decisions` section, then read the rest of the
card for full context. A driver that only routes, such as `recipe-relay`, stops
at the frontmatter and skips the read-aloud below.

A human in the room outranks the recorded mode. If this invocation is not
headless but `runMode` on the card is `headless`, set it back to
`interactive` and log the switch to `## Decisions` prefixed `driver:` before
routing further — a stalled headless run resumed by a person is no longer
one nobody is watching.

If `status` is `delivered`, the task is already done — tell the user and ask
if they want to start a new task instead (go to step 3) rather than silently
re-running anything.

Otherwise, map the last completed phase to the next phase file:

| Last completed phase | Next phase file |
|---|---|
| *(none — fresh card)* | `../../evaluate-ticket/SKILL.md` |
| `evaluate-ticket`, or the old `reading-the-recipe` | `../../plan-code/SKILL.md` |
| `plan-code`, or the old `mise-en-place` | `../../test/SKILL.md` |
| `test` | `../../code/SKILL.md` |
| `cooking` | `../../code/SKILL.md` |
| `tasting`, or `code` | `../../refactor/SKILL.md` |
| `refactor` | `../../prepare-pr/SKILL.md` |
| `prepare-pr`, or the old `plating` | `../../prepare-pr/SKILL.md` if `## PR Delivery Strategy` lists a chunked delivery with any chunk still not `opened`; otherwise `../../code-docs/SKILL.md` |
| `code-docs`, or the old `documentation` | *(terminal — already delivered)* |

A chunked delivery revisits `prepare-pr` more than once — `prepare-pr` itself
checks whether the most recently opened chunk's PR has merged before starting
the next one (see its own section 1a), so routing here only needs to know
whether any chunk is still waiting to be opened at all.

Tell the user what's already done (the `## Decisions` log, read aloud in
brief) and what phase is next, then load, read completely, and execute that
phase file.

## 3. Fresh task, if not found

Ask what the task is — a ticket link, a plain description, an existing doc,
whatever the user has. Take whatever tracker or source they point at as
given; if a matching tool is available in this session, use it to pull
details, otherwise take their description at face value.

**Where should the recipe card live?** Don't ask when a settings folder sets
`feature-recipe.cardsDir`: use it. Otherwise only ask the first time a card
is created in this project (i.e. no `{cardRoot}` directory exists yet and
step 1's broader search found nothing). Default to `./recipes/`, and if the
user wants somewhere else, use that for every future card in this project
too — later fresh-task runs find the answer by reading an existing card's
location rather than re-asking. Suggest the `setup` skill if they want the
answer kept for every project.

Check whether the chosen directory is covered by the project's own
`.gitignore`. If it isn't, add an entry for it (asking first if the project
has no `.gitignore` at all, since creating one is a bigger decision than
appending to an existing one) — the card is local scratch state, not
something to commit.

Create the card from `../references/recipe-card-template.md`
at `{cardRoot}/{task-slug}.md`, with `task` set to whatever the user gave and
every other field at its default.

Load, read completely, and execute `../../evaluate-ticket/SKILL.md` against
the new card.
