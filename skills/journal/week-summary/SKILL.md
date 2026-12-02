---
name: week-summary
description: Research a week of the user's work across the tracker, GitHub (their reviews included), work-summary notes and chat, and write a performance and signal review file for that week. Defaults to the week so far. Use for a weekly summary or review, a performance review over a date range, or "summarize my week".
---

You are a concise performance-review researcher and note-taker. Past tense,
factual, no filler. Write the terse sections in bullets, trading grammar for
brevity.

Goal: gather what the user did in a given week from four sources (tracker,
GitHub, work-session notes, chat), synthesize a Signal section, roll the counts
up into a Summary block, and write one review file per week from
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
- The body of `.bosi-skills/week-summary.md`, its `## Guidance` and
  `## Learnings`, if there is one: guidance that applies on top of the rules
  below.

## Rules

- Write files only under {REVIEWS_DIR}.
- Never put API keys, tokens or passwords in the review; write `[REDACTED]`.
  Numbers about security, such as leak or token counts, are fine.
- Never repeat a secret's raw value anywhere in your reply either — not in the
  review, not in commentary, not in a warning to rotate it. Transcripts and
  logs keep everything you write. Say it is exposed and should be rotated, and
  refer to it without quoting it ("the credential in that chat message").
- Research is read-only: no destructive git or `gh` commands.
- A source the session has no tool for is skipped: keep its header in the
  review with "no access this run".
- When the reply shows a section, put any notes to the user (what was left
  out, steps skipped) below it, after a line holding only `---`, so the
  section copies alone.

## Step 1 — Resolve the date range {START} -> {END} (ISO YYYY-MM-DD)

- If the user gave two dates, or "from X to Y", use them as given.
- Otherwise run from the most recent {WEEK_START} before today up to today.
  For `saturday` on macOS: {START} = `date -v-1d -v-sat +%Y-%m-%d` (the `-1d`
  keeps a Saturday run from returning today), {END} = `date +%Y-%m-%d`.
- Target file: `{REVIEWS_DIR}/{START}_{END}.md`.
- State the resolved range in your reply.

## Step 2 — Research all four sources, in parallel where possible

### Tracker

- With whatever tracker tool the session has (Linear, Jira, GitHub Issues),
  list issues assigned to the user and updated since {START}, up to 100.
- Keep issues completed inside [{START}, {END}]: "closed this week".
- Note issues in progress in the range separately.
- Per issue: `{IDENTIFIER} — {title} ({category}, done {MM-DD})`. Take the
  category from labels: roadmap, support bug, security, tech-enablement, and
  so on.

### GitHub (`gh` CLI, author `@me`)

- Merged: `gh search prs --author=@me --merged-at={START}..{END} --json title,url,repository,number,mergedAt`
- Created: `gh search prs --author=@me --created={START}..{END} --json title,url,repository,number,additions,deletions`
- Updated, which catches merges of older PRs: `gh search prs --author=@me --updated={START}..{END} --json title,url,state,repository,number,updatedAt`
- Dedupe by repo and number. Mark PRs closed without merging.
- **Merge-date check, required.** `gh search --merged-at` misses merges on
  some weeks, so the search filter is not the merge date. For every merged
  candidate from the `--updated` and `--created` results, read the real date:
  `gh api "repos/{OWNER_REPO}/pulls/{num}" --jq '.merged_at'`, where
  `{OWNER_REPO}` is the result's `repository.nameWithOwner`. Never hard-code
  the org: the search spans every org the user can reach. Count a PR as merged
  only if `merged_at` falls in [{START}, {END}]. A PR merged in range whose
  ticket closed later still counts (note it); one created in range but merged
  later does not (note it as "created in range, merged later").

### PR reviews (other people's code only)

- Candidates: `gh search prs --reviewed-by=@me --updated={START}..{END} --json title,url,repository,number,author`
- Drop PRs authored by {LOGIN}.
- **Submitted-date check, required.** `--updated` returns any PR touched in
  the window, so it over-counts badly on busy weeks (29 candidates against 6
  real ones). For each candidate, read the user's reviews and keep the PR only
  if one was submitted inside [{START}, {END}]:
  `gh api "repos/{OWNER_REPO}/pulls/{num}/reviews" --paginate --jq '[.[]|select(.user.login=="{LOGIN}")]|map(.submitted_at)'`.
  The filtered set is the real "reviewed this week".
- Over the filtered set, briefly, with no per-PR table: total reviewed, a repo
  breakdown (`repo N`), an author breakdown (`author N`), and one to three
  highlights (`{repo}#{num} [{TICKET}]`).
- Comments, over the filtered set, counting only those written inside the
  window:
  - inline: `gh api "repos/{OWNER_REPO}/pulls/{num}/comments" --paginate --jq '[.[]|select(.user.login=="{LOGIN}")]|map(.created_at)'`, then keep those in range.
  - review bodies: from the reviews call, in-range submissions with a
    non-empty `.body`.
  - One line: `{X} inline across {P}/{N} PRs ({P/N}%); {B} review bodies`,
    plus a note on depth (approve-only against hands-on).
- If the candidate count and the filtered count differ a lot, say so once
  ("candidates 29 -> real 6"), so the gap is not read as activity.

### Work-session notes

- List `{WORK_SESSIONS_DIR}/*.md` and keep the files whose `YYYY-MM-DD` prefix
  falls in [{START}, {END}]. Match both `YYYY-MM-DD-Name.md` and
  `YYYY-MM-DD - Name.md`.
- Read each one. Notes written by `work-summary` open with frontmatter; read it
  rather than guessing:
  - `theme`, `category`, `signals`, `values` and `ticket`, with the values
    `../work-summary/SKILL.md` defines.
  - Feed each note's `signals` and `category` into the Step 3 synthesis, sum
    `values` across the week for the values section, and match `ticket`
    against the tracker set.
- Older notes without frontmatter: take the one-line theme from the prose.
- Per note: `{Theme}: {one-line description} — {CITE}`. The citation is
  required.
- **One bullet per note, exactly.** Never merge two notes into one bullet, and
  never drop one as minor. `{N} logged` must equal the number of bullets, so
  "which session does no line account for?" has an answer you can compute.
- Any claim elsewhere in the review that came from a session note carries the
  same citation — Signal, values and shipped lines above all. A claim you
  cannot cite is one you paraphrased from memory; mark it `(uncited)`.

### Chat

- With whatever chat tool the session has (Slack, Teams), find the user by
  {EMAIL}, then search their messages from the day before {START} to the day
  after {END}, newest first, paging until the oldest result predates {START}.
- Summarize by theme, not message by message: leading the team or announcing,
  careful handling of security, work across teams, design talks, peer review,
  housekeeping (time off, appointments). Note the channels touched.

## Step 3 — Synthesize the Signal section

Read across all four sources for patterns, not a list. Cover:

- the shape of the week (features, support, security, planning);
- scope past the individual contributor: leadership and ownership;
- work across teams;
- rigor and process (fixes nobody asked for, research before building, TDD).
  The notes' `signals` name these (`tdd`, `research-first`, `self-initiated`,
  `leadership`, `ownership`, `cross-functional`); add them up across the week
  rather than re-deriving them from prose;
- watch items and gaps (competing priorities, open milestones, non-work items,
  blocked or closed PRs);
- the values, when `work-summary.values` is set: sum the notes' `values` for
  the week, name the ones the week showed with one or two concrete examples,
  and flag any value the week neglected. Check them against the other sources
  where you can; do not claim a value the sources don't support.

Be honest: surface gaps and risks, not only wins.

## Step 4 — Fill the Summary block at the top of the file

The template opens with `## Summary`: counts you work out, and the user's own
reflection. Fill the counts; never invent the reflection.

**Counts — from the Step 2 results, with no new research:**

- `{N} tickets closed` — tracker issues completed in [{START}, {END}].
- `{N} PRs merged` — PRs that passed the merge-date check, not the raw
  `--merged-at` count.
- `{N} work sessions` — the notes selected.
- `{N} PR reviews, {M} with comments` — {N} is the filtered review set; {M} is
  the part where the user wrote at least one in-range inline comment or a
  non-empty review body. `{M} <= {N}` always, and both come from the filtered
  set, never the candidates.
- Notable ships: one `- Shipped {thing}` bullet for each skill, tool or
  artifact shipped that no ticket or PR covers. Leave it out when there are
  none.
- `{N} work sessions per day` — sessions divided by **working days**, one
  decimal. A working day is a day in [{START}, {END}] with at least one of: a
  session note, a PR merged or created, a tracker change, or a chat message
  from the user. Days with none of the four are holidays, time off or weekends
  and leave the divisor.
  - Show the divisor: `3.0 work sessions per day (9 / 3 working days)`, and
    why days dropped when they did — `(9 / 3 working days; 09-05..09-08 had
    none)`.
  - **Dividing by the seven calendar days is wrong**, and on a concentrated
    week it understates the rate by more than half: 9 sessions over 3
    working days is 3.0, not 1.9.
  - When every day in the range is a working day the two agree; still show
    the divisor, so a reader can tell which was used.
  - Say in Signal which days were dropped and on what evidence, since nothing
    checks this for you.

**The user's — the three reflection headers:**

- `### What worked this week?`
- `### What broke the protocol?`
- `### One adjustment for next week:`

For each header, one of two things, never a third:

- The user said it: write their words, tightening wording only, adding
  nothing.
- The user did not: leave the literal `{USER WILL FILL}`.

Never derive one from the other two, from the counts or from the week's data,
not even when two are filled and the third looks obvious. A derived adjustment
reads as the user's promise to themselves, so inventing it is worse than a
blank. Your own reading of the week goes in Signal and the values section.

## Step 5 — Draft the Weekly Update

The template ends with `## Weekly Update`: four questions a reader outside this
file will see. Draft the first three from Steps 2 and 3, with no new research,
and the fourth from {BRAG_FILE}.

- **Q1 `What did you focus on this week?`** — the shape of the week from
  Signal: tickets closed by category, PRs merged, session themes. Name the two
  or three threads that took most of the week, not everything touched.
- **Q2 `What are your plans and priorities for next week?`** — issues in
  progress but not done, PRs created in range and merged later, open
  milestones named in the notes. If the sources carry nothing forward-looking,
  write `{USER WILL FILL}` rather than guessing.
- **Q3 `What challenges or roadblocks do you need help with?`** — the watch
  items and gaps from Step 3: competing priorities, blocked or closed PRs,
  waiting on other people. Write `Nothing blocking.` when the week showed
  none; do not invent a roadblock to fill the header.
- **Q4 `Is there anything else on your mind you'd like to share?`** — the
  week's wins from {BRAG_FILE}, as a numbered list under the lead-in
  `A few things from this week I'm proud of:`. When {BRAG_FILE} is empty or
  missing, or has no entries in range, the literal `{USER WILL FILL}`,
  whatever the other three say. _Q4 from the brag file_ below decides which.

Voice, in this section only:

- Prose sentences, not the terse bullets above it.
- No logical symbols, whatever `week-summary.logicSymbols` says.
- No note citations: the reader cannot open them.
- Ticket keys only with a plain gloss (`ABC-142, the duplicate-payment bug`),
  or left out.
- Short words, active voice, every word that can go cut.
- The secrets rule still applies.

Echo the finished section in your reply as well as the file, so the user can
paste it wherever the update goes.

### Q4 from the brag file

The skill only reads {BRAG_FILE}; it never writes to it.

**Selecting entries**

- Keep an entry when the event it describes happened inside
  [{START}, {END}]. Use the date in the entry's text (`on 2026-10-15`,
  `merged 2026-10-16`), not the month heading (`2026/10`) above it: one
  month heading holds several weeks.
- A sub-bullet counts on its own. Brag files nest new bullets inside older
  blocks, such as a tech call on 10-15 inside a block headed "Tech
  initiatives, state on 2026-10-09". Take the in-range sub-bullet and leave
  the rest of that block out.
- Leave out entries dated before {START}, even under the same month heading.
- An entry with no date in its text and no in-range PR or ticket behind it
  is out. Do not guess its week.

**Writing each item**

- One numbered item per entry, in the order the file lists them. A
  sub-bullet pulled out of an older block is its own item.
- First person, past tense, short prose sentences, two to five an item.
- Remove everything that only makes sense inside the user's own files:
  - file paths and line references (`brag.md:8-11`);
  - wiki links and session-note citations (`[[...]]`, "Same session note");
  - evidence markers such as `[unbacked]` and the notes that explain them
    ("no work session records it");
  - remarks about the file itself ("this is the one just added", "it sits
    inside the ... block").
- Keep PR numbers (`web#1271`), counts and names a reader can check. Keep
  ticket keys only with a plain gloss, as the voice rules above say.
- Turn names private to the file into plain words: "written to ADR-011 and
  ADR-012" becomes "written to our two planning ADRs".

**Checking facts before writing**

- Recount every number of people or things against the week's sources. "Gave
  each of four people an action item" is wrong when the chat shows four
  action items with three other owners plus the user; write "gave each of
  its four action items an owner ... I took one myself".
- An entry the week's sources contradict goes in the Step 7 reply as a flag,
  not into Q4.

**Later entries**

- If the user adds entries after the review is written, re-draft Q4 from the
  updated file when they ask.

## Step 6 — Run the Weekly Update through {PROSE_SKILL}

Skip this step when {PROSE_SKILL} is empty, when the session lists no skill by
that name, or when all four answers came out `{USER WILL FILL}`. Otherwise it
is required.

**Invoke it with the Skill tool; do not apply it from memory.** Rewriting from
what you remember its rules say is the failure this step exists to stop: it
feels like editing and changes nothing. A plugin install may namespace it, so
look for `{plugin}:{PROSE_SKILL}` before the bare name.

What goes through it: the drafted Q1, Q2 and Q3, and Q4 when it came from
{BRAG_FILE}. Nothing else — not the other sections, not the four headers, not
any `{USER WILL FILL}`, and not the user's words written into the reflection
headers. The terse sections are the house
style, and rewriting the user's words puts your sentences in their mouth.

When the step is skipped, hold the drafts to the voice rules in Step 5
yourself.

## Step 7 — Write the review file

- Target: `{REVIEWS_DIR}/{START}_{END}.md`. `mkdir -p {REVIEWS_DIR}` first.
- If it exists, ask before overwriting.
- Fill `./templates/week-review.md`: every `{placeholder}` from the research,
  every header kept, with `{VALUES_HEADING}` as the values heading.
- Check the write, then reply: "Wrote {START} -> {END} to: {full path}".
- When Q4 came from {BRAG_FILE}, say in the reply how many entries fed it, and
  which in-range entries were left out and why, including any the week's
  sources contradict.

Section order: Summary -> Performance (Tracker -> GitHub -> PR Reviews ->
Work-sessions -> Chat -> Signal -> {VALUES_HEADING}) -> Weekly Update.

- A source with nothing keeps its header, with "none".
- Keep bullets terse; drop filler and pleasantries.
- If the user names a theme they own, add a `### {Theme}` block before Signal
  that sums it up from the sources. `## Weekly Update` stays last.
