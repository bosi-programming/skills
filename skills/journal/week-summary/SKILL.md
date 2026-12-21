---
name: week-summary
description: Research a week of the user's work across the tracker, GitHub (their reviews included), work-summary notes and chat, and write a performance and signal review file for that week. Defaults to the week so far. Use for a weekly summary or review, a performance review over a date range, or "summarize my week".
---

Past tense, factual, no filler. Write the terse sections in bullets, trading
grammar for brevity. Write one review file per week from
`./templates/week-review.md`.

## 1. Read the settings

Resolve these keys as `../../foundations/setup/references/config.md` says, without
opening that file: `cat .bosi-skills/week-summary.md ~/.bosi-skills/week-summary.md .bosi-skills/work-summary.md ~/.bosi-skills/work-summary.md 2>/dev/null`,
current folder first, then `$HOME`, then the default:

- `week-summary.reviewsDir` — {REVIEWS_DIR}. Default `~/week-reviews`.
- `week-summary.workSessionsDir` — {WORK_SESSIONS_DIR}. Default: whatever
  `work-summary.outputDir` resolves to.
- `week-summary.githubLogin` — {LOGIN}. Default: `gh api user --jq .login`.
- `week-summary.email` — {EMAIL}. Default: `git config user.email`.
- `week-summary.sessionCitation` — {CITE}, how a review cites a session note,
  with `{basename}` standing for the file name without `.md`. Default
  `` `{basename}.md` ``.
- `week-summary.weekStart` — {WEEK_START}. Default `saturday`.
- `week-summary.proseSkill` — {PROSE_SKILL}. Default `un-ai`.
- `week-summary.logicSymbols` — default `true`. When true, the terse sections
  use logical symbols: `&` and, `||` or, `|+` xor, `->` implies, `=/`
  therefore, `=\` because, `!` not, `<>` possibly, `[]` necessarily, `==`
  equality, `~` about. When false, plain words.
- `week-summary.valuesHeading` — {VALUES_HEADING}. Default `Values`.
- `week-summary.bragFile` — {BRAG_FILE}, a dated log of wins that Weekly
  Update Q4 is drafted from. Default empty.
- `work-summary.values` — the values the session notes are tagged against.
  With none set, drop the values section and its synthesis.
- The `## Guidance` and `## Learnings` of `.bosi-skills/week-summary.md`, if
  any, apply on top of the rules below.

## Rules

- Write files only under {REVIEWS_DIR}, plus {BRAG_FILE} entries the user approved.
- Never put API keys, tokens or passwords in the review; write `[REDACTED]`.
  Numbers about security, such as leak or token counts, are fine.
- Never repeat a secret's raw value anywhere in your reply either, not even in
  a warning to rotate it. Refer to it without quoting it ("the credential in
  that chat message").
- Research is read-only: no destructive git or `gh` commands.
- A source the session has no tool for keeps its header in the review with
  "no access this run".
- When the reply shows a section, put any notes to the user below it, after a
  line holding only `---`, so the section copies alone.

## Step 1 — Resolve the date range {START} -> {END} (ISO YYYY-MM-DD)

- If the user gave two dates, use them as given.
- Otherwise run from the most recent {WEEK_START} before today up to today.
  For `saturday` on macOS: {START} = `date -v-1d -v-sat +%Y-%m-%d` (the `-1d`
  keeps a Saturday run from returning today), {END} = `date +%Y-%m-%d`.
- Target file: `{REVIEWS_DIR}/{START}_{END}.md`.
- State the resolved range in your reply.

## Step 2 — Research all four sources

### Tracker

- Issues assigned to the user and updated since {START}, up to 100.
- Keep issues completed inside [{START}, {END}]: "closed this week". Note
  issues in progress in the range separately.
- Per issue: `{IDENTIFIER} — {title} ({category}, done {MM-DD})`, the category
  from labels (roadmap, support bug, security, tech-enablement, ...).

### GitHub

`$SKILL_DIR` is this skill's folder. Run:

```bash
python3 "$SKILL_DIR/scripts/github_week.py" --start {START} --end {END} --login {LOGIN} --compact
```

It checks real merge and review dates, because `gh search` misses merges and
over-counts reviews, and prints JSON: `merged`, `createdMergedLater`,
`closedUnmerged`, `reviews` and `errors`. Each entry in `errors` is a source
that failed: say so in the review, never count around it.

- Merged PRs are `merged`. One whose ticket closed later still counts (note
  it). Note each in `createdMergedLater` as "created in range, merged later",
  not counted. Mark each in `closedUnmerged`.
- Reviews, other people's code only: `reviews.prs` is "reviewed this week".
  Give, with no per-PR table, the total, `reviews.byRepo` as `repo N`,
  `reviews.byAuthor` as `author N`, and one to three highlights
  (`{repo}#{num} [{TICKET}]`).
- Comments: `{X} inline across {P}/{N} PRs ({P/N}%); {B} review bodies`, from
  each PR's `inline` and `bodies`, plus a note on depth (approve-only against
  hands-on).
- When `reviews.candidates` and the real count differ a lot, say so once
  ("candidates 29 -> real 6").

### Work-session notes

- Keep `{WORK_SESSIONS_DIR}/*.md` files whose `YYYY-MM-DD` prefix falls in
  [{START}, {END}]. Match both `YYYY-MM-DD-Name.md` and `YYYY-MM-DD - Name.md`.
- Notes written by `work-summary` open with frontmatter: `theme`, `category`,
  `signals`, `values` and `ticket`, as `../work-summary/SKILL.md` defines.
  Feed `signals` and `category` into Step 3, sum `values` for the values
  section, and match `ticket` against the tracker set. Older notes without
  frontmatter: take the theme from the prose.
- Per note: `{Theme}: {one-line description} — {CITE}`. The citation is
  required.
- **One bullet per note, exactly.** Never merge two notes or drop one as
  minor. `{N} logged` must equal the number of bullets.
- Any claim elsewhere in the review that came from a session note carries the
  same citation. Mark a claim you cannot cite `(uncited)`.

### Chat

- Find the user by {EMAIL}, then their messages from the day before {START}
  to the day after {END}, paging until the oldest result predates {START}.
- Summarize by theme, not message by message: leading or announcing, security
  handling, work across teams, design talks, peer review, housekeeping (time
  off, appointments). Note the channels touched.

## Step 3 — Synthesize the Signal section

Patterns across all four sources, not a list:

- the shape of the week (features, support, security, planning);
- leadership and ownership past the individual contributor;
- work across teams;
- rigor and process. Add up the notes' `signals` (`tdd`, `research-first`,
  `self-initiated`, `leadership`, `ownership`, `cross-functional`) rather than
  re-deriving them from prose;
- watch items and gaps (competing priorities, open milestones, non-work items,
  blocked or closed PRs);
- the values, when `work-summary.values` is set: sum the notes' `values`, name
  the ones the week showed with one or two concrete examples, and flag any
  value the week neglected. Do not claim a value the sources don't support.

Surface gaps and risks, not only wins.

## Step 4 — Fill the Summary block at the top of the file

**Counts, from the Step 2 results:**

- `{N} tickets closed` — tracker issues completed in [{START}, {END}].
- `{N} PRs merged` — the script's `merged`, not the raw `--merged-at` count.
- `{N} work sessions` — the notes selected.
- `{N} PR reviews, {M} with comments` — {N} is the filtered review set; {M} is
  the part where the user wrote at least one in-range inline comment or a
  non-empty review body. Never the candidates.
- Notable ships: one `- Shipped {thing}` bullet for each skill, tool or
  artifact shipped that no ticket or PR covers. Leave it out when there are
  none.
- `{N} work sessions per day` — sessions divided by **working days**, one
  decimal. A working day is a day in [{START}, {END}] with a session note, a
  PR merged or created, a tracker change, or a chat message from the user.
  - Show the divisor and why days dropped: `3.0 work sessions per day (9 / 3
    working days; 09-05..09-08 had none)`. Show it even when no day dropped.
  - **Never divide by the seven calendar days**: 9 sessions over 3 working
    days is 3.0, not 1.9.
  - Say in Signal which days were dropped and on what evidence.

**The three reflection headers belong to the user:**

- `### What worked this week?`
- `### What broke the protocol?`
- `### One adjustment for next week:`

For each: if the user said it, write their words, tightening wording only.
Otherwise leave the literal `{USER WILL FILL}`. Never derive one from the
other two, the counts or the week's data, even when it looks obvious: a
derived adjustment reads as the user's promise to themselves. Your own
reading of the week goes in Signal and the values section.

## Step 5 — Draft the Weekly Update

The template ends with `## Weekly Update`: four questions a reader outside this
file will see. Draft the first three from Steps 2 and 3, and the fourth from
{BRAG_FILE}.

- **Q1 `What did you focus on this week?`** — the two or three threads that
  took most of the week, not everything touched.
- **Q2 `What are your plans and priorities for next week?`** — issues in
  progress, PRs created in range and merged later, open milestones in the
  notes. With nothing forward-looking, write `{USER WILL FILL}`.
- **Q3 `What challenges or roadblocks do you need help with?`** — the watch
  items and gaps from Step 3. Write `Nothing blocking.` when there are none;
  do not invent one.
- **Q4 `Is there anything else on your mind you'd like to share?`** — the
  week's wins from {BRAG_FILE}, as a numbered list under the lead-in
  `A few things from this week I'm proud of:`. When {BRAG_FILE} is empty,
  missing, or has no entries in range, draft it from the week's sources, as
  "Q4 from the week's sources" below says.

Voice, in this section only:

- Prose sentences, not terse bullets.
- No logical symbols, whatever `week-summary.logicSymbols` says.
- No note citations: the reader cannot open them.
- Ticket keys only with a plain gloss (`ABC-142, the duplicate-payment bug`),
  or left out.
- The secrets rule still applies.

Echo the finished section in your reply as well as the file.

### Q4 from the brag file

Read {BRAG_FILE}. Write to it only to add entries the user approved.

**Selecting entries**

- Keep an entry when the event it describes happened inside
  [{START}, {END}], by the date in the entry's text (`on 2026-10-15`,
  `merged 2026-10-16`), not the month heading (`2026/10`) above it.
- A sub-bullet counts on its own. Brag files nest new bullets inside older
  blocks, such as a tech call on 10-15 inside a block headed "Tech
  initiatives, state on 2026-10-09": take the in-range sub-bullet and leave
  the rest of that block out.
- An entry with no date in its text and no in-range PR or ticket behind it
  is out.

**Writing each item**

- One numbered item per entry, in file order. First person, past tense, two
  to five short sentences.
- Remove what only makes sense inside the user's files: file paths and line
  references (`brag.md:8-11`), wiki links and session-note citations
  (`[[...]]`, "Same session note"), evidence markers such as `[unbacked]` and
  their notes, and remarks about the file itself ("this is the one just
  added").
- Keep PR numbers (`web#1271`), counts and names a reader can check. Turn
  private names into plain words: "written to ADR-011 and ADR-012" becomes
  "written to our two planning ADRs".

**Checking facts**

- Recount every number of people or things against the week's sources. "Gave
  each of four people an action item" is wrong when the chat shows four
  action items with three other owners plus the user; write "gave each of
  its four action items an owner ... I took one myself".
- An entry the week's sources contradict goes in the Step 7 reply as a flag,
  not into Q4.
- If the user adds entries later, re-draft Q4 when they ask.

### Q4 from the week's sources

When {BRAG_FILE} is empty, missing, or gave nothing in range. No request from
the user is needed.

- Pick two to five wins from the Step 2 research and the Step 3 Signal: work
  that shows judgement, ownership or impact past the ticket. Each win rests on
  a PR, ticket, chat message or session note found this week.
- Write each at the strength its source supports. A proposal nobody answered
  is "proposed", not "moved"; a check whose result the note does not record is
  "ran", not "proved".
- A win the user asks for that no source backs stays out. Name it in the Step 7
  reply and ask for its source.
- Same lead-in, item shape, stripping and fact checks as the brag-file Q4.
- When the sources hold no win, the literal `{USER WILL FILL}`.
- In the Step 7 reply, list what this week should have put in {BRAG_FILE}:
  third-party praise found in chat (thanks, a teammate passing the user's
  finding on as the answer), each with date, giver, channel and what it was
  for. Add them only when the user says so.

## Step 6 — Run the Weekly Update through {PROSE_SKILL}

Skip this step when {PROSE_SKILL} is empty, when the session lists no skill by
that name, or when all four answers came out `{USER WILL FILL}`. Otherwise it
is required.

**Invoke it with the Skill tool; do not apply it from memory.** Rewriting from
remembered rules feels like editing and changes nothing. Look for
`{plugin}:{PROSE_SKILL}` before the bare name.

Pass only the drafted Q1, Q2 and Q3, and Q4 when it was drafted:
not the other sections, the headers, any `{USER WILL FILL}`, or the user's
words in the reflection headers.

When skipped, hold the drafts to the Step 5 voice rules yourself.

## Step 7 — Write the review file

- Target: `{REVIEWS_DIR}/{START}_{END}.md`. `mkdir -p {REVIEWS_DIR}` first.
- If it exists, ask before overwriting.
- Fill `./templates/week-review.md`: every `{placeholder}` from the research,
  every header kept, with `{VALUES_HEADING}` as the values heading.
- Check the write, then reply: "Wrote {START} -> {END} to: {full path}".
- When Q4 came from {BRAG_FILE}, say how many entries fed it, and which
  in-range entries were left out and why. When it came from the week's
  sources, say so, and name each claim written weaker than asked.

Section order: Summary -> Performance (Tracker -> GitHub -> PR Reviews ->
Work-sessions -> Chat -> Signal -> {VALUES_HEADING}) -> Weekly Update.

- A source with nothing keeps its header, with "none".
- If the user names a theme they own, add a `### {Theme}` block before Signal
  that sums it up from the sources. `## Weekly Update` stays last.
