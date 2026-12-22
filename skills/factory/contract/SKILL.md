---
name: contract
description: "Extract shared data shapes between a parent ticket’s sub-issues into contract.json. Flag missing definitions before implementation."
---

# contract

The contract step for a parent and its sub-issues. Run alone or on a line, including parent lines via `open-restaurant` and `assembly-line`. It never invents a shape.
Prefix each log line `restaurant:` under `open-restaurant`, `unattended:` in a
headless run, `contract:` when run alone.

## Input

Provide a card path. Work card format:
`../feature-recipe/references/recipe-card-template.md`. Its `task` names the
parent. Service card (`../open-restaurant/SKILL.md`): `parent` names the parent. Read the parent, its comments and every sub-issue
through the session's tracker tool.

An issue with no sub-issues needs no contract: log it, write nothing else, and
end `done`.

With no card, neither `task` nor `parent`, or an issue the tracker cannot read,
stop, write nothing else, set `runStatus: blocked` and log it. There is no
verdict.

## Output

Update the same card:

- `## Contract` — `Comment: <link>`, then the JSON; made on a work card when
  missing.
- `## Decisions` — the verdict line.
- `## Open Questions` — on `gaps`, one `c<n>` entry per gap.
- `runStatus` — `needs-input` on `gaps`, `blocked` on bad input; untouched on
  `done`.
- `runQuestion` — `c1` on `gaps`, only where the card has the field.
- `lastTouched`.

`contract.json` lands at the root of the folder the session runs from, and the
`## Contract <id>` comment on the parent. The verdict is `done` or `gaps`. Keep `phase` and `phasesCompleted` unchanged.

## Settings

Resolve the key from the settings folder as `../../foundations/setup/references/config.md`
describes, without opening that file:
`cat .bosi-skills/open-restaurant.md ~/.bosi-skills/open-restaurant.md 2>/dev/null`, current
folder first, then `$HOME`, then the default:

- `open-restaurant.judgeModel` — the model of the contract sub-agent. Default
  `''`: the session's model.

## 1. Shapes

One sub-agent on `open-restaurant.judgeModel`, allowed to write files and
nothing else, lists each shape one sub-issue produces and another consumes:
`{ name, kind: api|event|config, producer, consumers, shape }`. It copies each
shape word for word from the issues and must never invent one; a part no issue
states goes to `gaps`. It writes `contract.json` at the folder root:
`{ "entries": [ { name, kind, producer, consumers, shape } ], "gaps": [ { name, issues, message } ] }`.
With no shared shape, `entries` is empty.

## 2. Post

Post `contract.json` as a `## Contract <id>` comment on the parent, `<id>` the
parent identifier, the body the heading and the JSON in a `json` block, gaps
included. Copy it into the card's `## Contract`: first line `Comment: <link>`
with the comment's link, then the JSON; make the section on a work card when
missing. A tracker write that fails is logged and the stage stops with
`runStatus: blocked`.

Every later step reads the latest `## Contract` comment on the parent, not the
file: the latest `## Contract` comment wins, since a person may have edited it.

## 3. Gaps

On any entry in `gaps`, write each gap to `## Open Questions` as `c1`, `c2`, …
(`- c1 — contract: <the shape of name between issues> — options: state it in the producer's issue | drop it — recommendation: state it in the producer's issue — answer:`),
set `runStatus: needs-input` (and `runQuestion` to `c1` where the card has the
field), log verdict `gaps` to `## Decisions`, update `lastTouched`, and end
`gaps`. A gap is never filled on the issue's behalf.

## 4. Done

With no gap, log verdict `done` to `## Decisions`, update `lastTouched`, and end
`done`. The line goes on.

## Headless

The driver already loaded `../feature-recipe/references/headless.md`:

- Prefix each log line `unattended:`. Never wait for input.
- Gaps are never answered on the issue's behalf, and no shape is invented.
- A gap is not a one-way door but a stop.

### Ending a run

On `gaps`:

1. Make section 3's writes.
2. Set `runStatus: needs-input` and `runQuestion` to the first gap's id, where
   the card has the field. Leave `runNext`, `phase` and `phasesCompleted` alone.
3. Log the stop to `## Decisions`.

## Stage rules

Follow the prompt's `Stage rules:` without rereading. Otherwise, before step one,
run `cat .bosi-skills/contract.md ~/.bosi-skills/contract.md 2>/dev/null`
and apply `## Guidance` and `## Learnings` per `../../foundations/setup/references/config.md`.
These rules override defaults, not stop conditions. Append them under `Stage rules:`
to every sub-agent prompt.
