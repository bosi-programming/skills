---
name: week-summary
description: "Write a weekly or date-range performance review from tickets, GitHub, session notes and chat. Use for “summarize my week”."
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
- Redact API keys, tokens and passwords as `[REDACTED]`. Never echo a secret,
  even in rotation warnings. Security counts (leaks, tokens) are fine.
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

Use the JSON (`merged`, `createdMergedLater`, `closedUnmerged`, `reviews`)
for actual merge and review dates, not `gh search`. Report each failure in
`errors`; never count around failures.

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
- Read `work-summary` frontmatter (`../work-summary/SKILL.md`): `theme`,
  `category` and `signals` for synthesis, `values` for totals, `ticket` to
  match tracker issues. Infer theme from prose for legacy notes.
- Exactly one bullet per note: `{Theme}: {one-line description} — {CITE}`.
  Never combine or drop notes. `{N} logged` must equal bullet count.
- Repeat the citation on every claim drawn from a note elsewhere. Mark
  uncitable claims `(uncited)`.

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
- `{N} PR reviews, {M} with comments` — filtered reviews, never candidates.
  Count in {M} those with an in-range inline comment or nonempty review body
  by the user.
- Notable ships: one `- Shipped {thing}` per shipped skill, tool or artifact
  not covered by tickets or PRs. Omit if none.
- `{N} work sessions per day` — divide by **working days** only, never calendar
  days. Count each in-range day with a note, PR merge or creation, tracker
  change or user chat message. Use one decimal and always show the divisor,
  even without exclusions: `3.0 work sessions per day (9 / 3 working days;
  09-05..09-08 had none)`. Explain exclusions and give evidence in Signal.

**The three reflection headers belong to the user:**

- `### What worked this week?`
- `### What broke the protocol?`
- `### One adjustment for next week:`

Use only the user's own words, lightly tightened, else literal `{USER WILL FILL}`.
Never infer reflections from data or other answers. Put your interpretation
in Signal and values.

## Step 5 — Draft the Weekly Update

The template ends with `## Weekly Update`: four questions a reader outside this
file will see. Draft the first three from Steps 2 and 3, then choose Q4 evidence below.

- **Q1 `What did you focus on this week?`** — the two or three threads that
  took most of the week, not everything touched.
- **Q2 `What are your plans and priorities for next week?`** — issues in
  progress, PRs created in range and merged later, open milestones in the
  notes. With nothing forward-looking, write `{USER WILL FILL}`.
- **Q3 `What challenges or roadblocks do you need help with?`** — the watch
  items and gaps from Step 3. Write `Nothing blocking.` when there are none;
  do not invent one.
- **Q4 `Is there anything else on your mind you'd like to share?`** — the
  week's wins as a numbered list under the lead-in
  `A few things from this week I'm proud of:`.

For this section only, use prose sentences. Omit terse bullets, note citations
and logical symbols regardless of `week-summary.logicSymbols`. Omit ticket keys or gloss them
(`ABC-142, the duplicate-payment bug`). Keep secrets redacted.
Echo the finished section in your reply.

### Q4: choose the evidence

If {BRAG_FILE} is set and exists, read `./references/q4-brag.md` to select in-range wins. If the file is unset, missing, empty or yields no entries in range, follow `./references/q4-sources.md` instead. Use the rules below for either source.

**Writing each item**

- One numbered item per win, in file order for {BRAG_FILE}. First person, past tense, two
  to five short sentences.
- Strip file paths and line references (`brag.md:8-11`), wiki links (`[[...]]`),
  session citations, evidence tags (`[unbacked]`) and their notes, and remarks
  about the file itself.
- Keep verifiable PR numbers (`web#1271`), counts and names. Translate private
  names to plain terms ("our two planning ADRs").

**Checking facts**

- Recount people and things against sources. Four assignments need not mean
  four other owners; account for any the user took.
- Flag contradicted entries in Step 7 instead of including them in Q4.
- Re-draft on request after later additions.

## Step 6 — Run the Weekly Update through {PROSE_SKILL}

Skip only for empty or unavailable {PROSE_SKILL}, or four `{USER WILL FILL}`
answers. If skipped, enforce Step 5 voice yourself.

Otherwise invoke via Skill tool, never from memory. Try `{plugin}:{PROSE_SKILL}`
before the bare name. Pass only drafted answers Q1–Q4, excluding headers,
placeholders, reflections and other sections.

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
