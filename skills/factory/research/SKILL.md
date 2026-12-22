---
name: research
description: "Answer a spike ticket’s questions using project and web sources. Post findings for approval before closing the spike."
---

# research

The stage that runs a spike. A spike ticket asks questions and names the doc
that answers them; this stage answers each question, cites its sources, posts
the doc on the ticket and stops for a person to approve it. It opens no
tickets: `plan-work` turns the decision into tickets afterwards.

It runs as a stage on the `spike` line under `assembly-line`, and also runs
alone. Append any project rules from the driver verbatim under `Project rules:`. Prefix each log line `relay:`
under `recipe-relay`, `line:` under `assembly-line`, `unattended:` in a
headless run, and `research:` when run alone.

## Input

Path to a work card matching `../feature-recipe/references/recipe-card-template.md`.
Its `task` names the spike ticket. Read the ticket and its comments through the
session's tracker tool.

With no card, no `task`, or a ticket the tracker cannot read, stop, write
nothing else, set `runStatus: blocked` and log it. There is no verdict.

## Output

Update the same card:

- `## Findings` — one block per question, then the link of the posted comment.
  A second round appends `### Round <n>` instead of replacing the section.
- `## Decisions` — one line for the verdict.
- `## Open Questions` — one entry per question left `open`.
- `runStatus` — `gate` while the stage waits for a person.
- `lastTouched`.

The verdict is `approved` or `changes`. The stage leaves `phase` and
`phasesCompleted` alone, opens no ticket and commits no code.

## 1. Read the questions

Read the ticket's `## Questions` and `## Output`. Each item under `## Questions`
is one question, numbered in order. `## Output` names the doc to write: its
title and what it holds. Note every source the ticket names: links, files,
tickets, people's notes.

With no `## Questions` or no `## Output`, stop with `runStatus: blocked` and
log which is missing.

## 2. Answer each question

Take the questions one at a time. Use the sources the ticket names first, then
the repo, then the web. Every claim in an answer carries a source: a link, a
`path:line`, or a command and its output. A claim with no source is left out.

A question the sources cannot answer stays `open`: write what was tried, give
no made-up answer, and write an entry to `## Open Questions` with the question
and what was tried.

To answer a question by running something, write throwaway code under
`{scratch}/research/`. It never goes in the checkout and is never committed: the stage ends with no tracked file changed.

## 3. Write the findings

Write `## Findings` on the card, one block per question:

```
### Q<n>: <question as the ticket states it>
Answer: <answer | open>
- <claim> — <source: link, path:line, or command and its output>
Tried: <what was tried>
```

`Tried:` appears only when the answer is `open`. The last line of the section is
`Output comment: <link | not posted — no tracker tool>`, written after
section 4.

## 4. Post the output

Post the doc `## Output` names as one new comment on the ticket, through the
session's tracker tool. It opens with the `## Output` heading and the
attribution line, then the doc's title, then one `### <question>` per question
with its answer and sources. An `open` question says so and lists what was
tried.

The comment is posted before the gate, so a person can read it while the line
waits. A rerun posts a new comment and never edits an old one. The stage opens no tickets.

With no tracker tool in the session, post nothing: the doc stays in
`## Findings`, `Output comment:` reads `not posted — no tracker tool`, and the
gate question says it was not posted.

## 5. Gate

The comment of section 4 is posted before the gate. Set `runStatus: gate`. Write the question to `## Open Questions` ("approve the
findings of <ticket>, or say what to change"), post it in chat and stop. The
stage is `gate: human`: `assembly-line` resumes it with the person's answer.

- Approval: log verdict `approved` to `## Decisions`, update `lastTouched` and
  end `approved`. The line ends here.
- A request for changes: log verdict `changes` with what to change, update
  `lastTouched` and end `changes`. The line goes back to `research` at most
  twice, then to a person. The rerun starts at section 2 on the questions the
  person named, appends a `### Round <n>` block to `## Findings` and posts a
  new comment.

## Auto gates

Enable only with the exact prompt line `Auto gates: on`. With no
such line it is off, and section 5 stops at the gate.

When on, section 5 takes its recommendation instead of stopping: approve. Log
`<prefix> auto-gate: research gate took approved` to `## Decisions` (an `auto-gate:` line), set
`runStatus` to `running`, update `lastTouched` and end `approved`. The line ends
there. Sections 1 to 4 run as written, and the comment of section 4 is still
posted before the verdict. A question left `open`, `blocked` and `needs-input`
still stop the stage. A `changes` verdict past the return limit has no safe
recommendation: its recommendation is `stop`, so write `needs-input`, and log
`<prefix> auto-gate: research past limit took stop`.

## Headless

The driver already loaded `../feature-recipe/references/headless.md`:

- Prefix each log line `unattended:`.
- A question the sources cannot answer stays `open`; it is never guessed at.
- A question with no reasonable default sets `runStatus: needs-input`.
- Section 5 is the stop: the run waits for a person, since approving findings
  is not a decision the run takes for them, except under _Auto gates_ above.

### Ending a run

At the gate, and on a bad input:

1. Write the entry to `## Open Questions`.
2. Set `runStatus: gate` at the gate, `blocked` on a bad input, or `needs-input` on a question with no default, and
   `runQuestion` to the entry's id where the card has the field. Leave
   `runNext`, `phase` and `phasesCompleted` alone.
3. Log the stop to `## Decisions`.

## Stage rules

Follow the prompt's `Stage rules:` without rereading. Otherwise, before step one,
run `cat .bosi-skills/research.md ~/.bosi-skills/research.md 2>/dev/null`
and apply `## Guidance` and `## Learnings` per `../../foundations/setup/references/config.md`.
These rules override defaults, not stop conditions. Append them under `Stage rules:`
to every sub-agent prompt.
