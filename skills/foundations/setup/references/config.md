# The settings folder

A folder, `.bosi-skills/`, holds the choices a person makes once instead of on
every run: where notes go, where recipe cards live, which mode runs when nobody
names one. It has one file per skill, `.bosi-skills/<group>.md`, named after
the part before the dot in each key below: `work-summary.outputDir` lives in
`work-summary.md`. The skills in this plugin read it; the `setup` skill writes
it.

## Where it lives

A skill looks in two places, in this order:

1. The current folder: `./.bosi-skills/<group>.md` in the directory the
   session runs from.
2. `$HOME`: `~/.bosi-skills/<group>.md`.

Each setting falls back on its own. For every key a skill needs, it takes the
value from the current folder if that file sets it, from `$HOME` if that one
does, and from the default below if neither does. So a project file can change
one setting and leave the rest to `$HOME`. A list or map is one value: the
nearer file's list replaces the other's whole, it does not merge into it.

No folder or no file at all is fine. Every key has a default, and no skill
stops or asks because a file is missing. A key a skill does not know is
ignored. Other files may sit in the folder, such as the `assembly-line` run log
or a `README.md` for people; no skill reads them as settings.

## Format

A file's frontmatter holds its group's keys, without the group prefix. The body
under it is guidance the skill follows on top of its own rules, in two
sections:

- `## Guidance`, written by a person.
- `## Learnings`, written by the factory skills as `## Writing a learning`
  says, and by a person who wants to.

A skill reads its guidance from both files, the current folder's first, and
when the two disagree the current folder wins. Within one file, `## Guidance`
beats `## Learnings`. A file may hold only guidance and no frontmatter, such as
`judge.md`.

A project file is the place for guidance that lasts only while a project does:
`.bosi-skills/recipe-relay.md` in one project reaches every sub-agent the relay
runs there, and deleting it ends that. `.bosi-skills/assembly-line.md` reaches
every sub-agent the line runs, and the line reads `.bosi-skills/recipe-relay.md`
when it has none. `.bosi-skills/better-code-review.md` reaches the review's
sub-agents the same way, including a single compact reviewer. `.bosi-skills/plan-work.md` holds a team's
planning rules on top of the standard `plan-work` plans against.

```markdown
---
outputDir: ~/work-sessions
---

## Guidance

- Tag a session with a value only when it cost something.

## Learnings

- 2026-11-30: Read the brag file before the Weekly Update. (BOS-12, week-summary)
```

`./assets/bosi-skills/`, beside the `setup` skill, holds the full template:
one file per group with every key and its default.

## Moving from `.bosi-skills.md`

Versions before 4.0.0 read one file, `.bosi-skills.md`. The skills no longer
read it. `setup` splits it into the folder with `scripts/split-config.py`: each
frontmatter group becomes `<group>.md`, each `## <skill>` section of the body
becomes that file's `## Guidance`, and prose above the first section goes to
`README.md`.

## Keys

| Key | Default | What it does |
|---|---|---|
| `work-summary.outputDir` | `~/work-sessions` | Folder `work-summary` writes its notes to. |
| `work-summary.frontmatter` | `{}` | Fixed keys added to every note's frontmatter, word for word, such as a document type another tool reads. |
| `work-summary.values` | `[]` | Values to tag a session against, each a `slug` and the `text` that defines it. Empty drops the `values` key and the `## Values` section. |
| `work-summary.valuesSource` | `''` | Where the values come from, so the skill can re-read them if they may have changed. |
| `week-summary.reviewsDir` | `~/week-reviews` | Folder `week-summary` writes its weekly reviews to. |
| `week-summary.workSessionsDir` | `work-summary.outputDir` | Folder `week-summary` reads the week's session notes from. |
| `week-summary.githubLogin` | `gh api user --jq .login` | GitHub login whose PRs and reviews count as yours. |
| `week-summary.email` | `git config user.email` | Email used to find you in the chat tool. |
| `week-summary.sessionCitation` | `` `{basename}.md` `` | How a review cites a session note; `{basename}` is the file name without `.md`, e.g. `[[notes/{basename}]]` for a wiki. |
| `week-summary.weekStart` | `saturday` | Day a week starts on when the request gives no dates. |
| `week-summary.proseSkill` | `un-ai` | Skill the Weekly Update prose goes through, when the session has it. Empty skips it. |
| `week-summary.logicSymbols` | `true` | Write the terse sections with logical symbols (`&`, `->`, `=/`). |
| `week-summary.valuesHeading` | `Values` | Heading of the section that sums up `work-summary.values` across the week. |
| `week-summary.bragFile` | `''` | Brag file whose entries dated inside the week become the Weekly Update's Q4. Empty keeps Q4 as `{USER WILL FILL}`. |
| `feature-recipe.cardsDir` | `./recipes` | Folder recipe cards go in, relative to the project root; `assembly-line`'s line board reads it. |
| `feature-recipe.defaultMode` | `regular` | Mode a recipe runs in when the request names none: `regular` or `headless`. |
| `feature-recipe.runWorkSummary` | `true` | Run `work-summary` at the end of Documentation, when the session has it. `false` skips it. |
| `feature-recipe.docsDestination` | `''` | Where Documentation writes the feature's docs, such as `./docs/features/` or "the team's Notion space". Empty means work it out from the project, or ask. `none` never writes docs. |
| `ship-pr.titleFormat` | `type(scope): subject [KEY]` | Shape of every commit header and PR title; the other common shape is `[KEY] type(scope): subject`. |
| `ship-pr.approvalGate` | `true` | Pause for approval before `git push` and `gh pr create`. `false` pushes and opens the PR without asking. |
| `ship-pr.draft` | `false` | Open the PR as a draft. |
| `ship-pr.validateCommands` | `[]` | Commands run from each repo's root before its commits, such as lint or tests; a failure aborts the commit. |
| `ship-pr.trackerServer` | `''` | MCP server that reads tickets. Empty skips the ticket lookup and describes the problem from the diff. |
| `better-code-review.defaultMode` | `conversation` | Output a review gives when the request names none: `conversation`, `page` or `headless`. |
| `better-code-review.reviewerModel` | `''` | Model for the Spec, Standards and Tests sub-agents. Empty means the model the review runs on. |
| `better-code-review.reviewMode` | `fast` | How the Slack mode treats the fresh clone of each PR: `fast` installs nothing and lists the checks that need dependencies as not verified; `slow` installs from the lockfile first so those checks run. |
| `recipe-relay.codingModel` | `''` | Model for the sub-agents that write tests and code in Cooking, and for the fix sub-agent in `review-fix`. Empty means the model the relay runs on. |
| `recipe-relay.startState` | `In Progress` | Tracker state the relay moves the task to when it takes it, before the first unit; it also assigns an unassigned task to the person running the relay. Empty skips the move. |
| `recipe-relay.reviewState` | `In Review` | Tracker state the relay moves the task to once its PR is open. Empty skips the move. |
| `recipe-relay.doneState` | `Done` | Tracker state the relay moves the task to when Documentation closes it. Empty skips the move. |
| `recipe-relay.uiReviewerModel` | `''` | Model for the UI reviewer that compares screenshots with the design, in `ui-review`. Empty means the model the session runs on. |
| `recipe-relay.routineModel` | `''` | Model for the Plating and Documentation units and the review sub-agent in `review-fix`. Empty means the model the relay runs on. |
| `a11y-check.devCommand` | `''` | Command that starts the app, run in the background by `a11y-check`. Empty makes the stage end `inconclusive`. |
| `a11y-check.baseUrl` | `''` | URL the app answers on; each route the card's `## Solution` names is joined to it. Empty makes the stage end `inconclusive`. |
| `assembly-line.codingModel` | `''` | Model for the test writers, the code writers and the fix agent, and for the fix sub-agent `assembly-line` hands `review-fix`. Empty means the model the line runs on. |
| `assembly-line.routineModel` | `''` | Model for `prepare-pr` and `code-docs`, and for the review sub-agent `assembly-line` hands `review-fix`. Empty means the model the line runs on. |
| `assembly-line.uiReviewerModel` | `''` | Model for the reviewer `assembly-line` hands `ui-review`. Empty means the model the line runs on. |
| `assembly-line.defaultModel` | `''` | Model for every `assembly-line` stage sub-agent no other model key names, such as `evaluate-ticket`, `plan-code`, `refactor`, `follow-ups` and `merge`, and for a together group none of whose stages has its own key. Empty means the model the line runs on. |
| `assembly-line.startState` | `In Progress` | Tracker state `assembly-line` moves the ticket to when it takes it, before the first stage, and `open-restaurant` moves the parent and each sub-issue to when they start; it also assigns an unassigned ticket to the person running the line. Empty skips the move. |
| `assembly-line.reviewState` | `In Review` | Tracker state `assembly-line` moves the ticket to once `prepare-pr` opens the PR. Empty skips the move. |
| `assembly-line.doneState` | `Done` | Tracker state `merge` moves the ticket to under `assembly-line`, in place of `open-restaurant.doneState`. Empty skips the move. |
| `assembly-line.runLog` | `~/.bosi-skills/runs.jsonl` | File `assembly-line` appends one JSON line to per stage run, shared by every project; `plan-assembly-line` reads it. `~` means `$HOME`. |
| `assembly-line.lineFile` | `{cardsDir}/{ticket}.line.json` | Local line file, relative to the project root; `{cardsDir}` is `feature-recipe.cardsDir` and `{ticket}` the ticket id. `assembly-line` reads it before the ticket's line comment and takes it when both exist. |
| `assembly-line.lineDestination` | `ticket` | Where `plan-assembly-line`, and `plan-work` through it, saves an approved line: `ticket` posts a line comment, `file` writes `assembly-line.lineFile`. |
| `assembly-line.delivery` | `pr` | How a line delivers: `pr` runs `prepare-pr` and `merge` as stages; `main` (a project that commits straight to its default branch, with no PR) runs them in the driver with no sub-agent: push, move the ticket, check CI. |
| `plan-assembly-line.autoApprove` | `false` | `true` makes `plan-assembly-line` save every line the validator accepts without waiting for approval. A `--auto` or `--no-auto` argument beats it. |
| `uml.outputDir` | `docs/uml` | Folder, relative to the project root, where `uml` keeps its `.puml` sources and `uml.json`. |
| `uml.plantumlJar` | `''` | Path to the PlantUML jar. Empty means the cache folder: `$XDG_CACHE_HOME/bosi-skills/uml/plantuml.jar`, else `~/.cache/bosi-skills/uml/plantuml.jar`. |
| `uml.plantumlServer` | `local` | `local` renders through the jar and Java; a URL, such as `https://www.plantuml.com/plantuml`, renders through that PlantUML server instead. |
| `uml.idleMinutes` | `30` | Minutes with no request before the `uml` page server stops itself. |
| `non-functional-requirements.docsDir` | `docs/projects` | Folder, relative to the docs repo root, that holds one folder per project; the NFR doc is `<docsDir>/<project>/nfr.md`. |
| `architecture-rules.rulesFile` | `ARCHITECTURE.md` | File name, relative to the root of the repo, app or library the rules cover, where `architecture-rules` writes them. |
| `open-restaurant.repoByLabel` | `{}` | Map from a sub-issue label to the folder of the repo it works in. Empty means take the repo from the sub-issue's text. |
| `open-restaurant.implementedState` | `In Review` | Tracker state a sub-issue moves to once its PR is open. Empty means no move. |
| `open-restaurant.doneState` | `Done` | State a merged sub-issue, and a parent with no open criterion, moves to (in `merge`). |
| `open-restaurant.envName` | `{parent}` | Name of the one QA env (in `qa`) per parent; `{parent}` stands for the parent identifier in lower case. |
| `open-restaurant.reviewChannel` | `''` | Chat channel the review request (in `review-request`) goes to once the PRs are ready. Empty skips the request. |
| `open-restaurant.judgeModel` | `''` | Model for the readiness judge (in `judge`) and the contract (in `contract`). Empty means the model the session runs on. |
| `open-restaurant.qaModel` | `''` | Model for the parent QA agent (in `qa`). Empty means the model the session runs on. |
| `open-restaurant.fixModel` | `''` | Model for the agent that fixes failed QA criteria (in `qa`). Empty means the model the session runs on. |
| `open-restaurant.autoGates` | `false` | `true` makes each human gate take its own recommendation, `merge` included, so the run goes on to the merged PR with no person in the chat. A `--auto` or `--no-auto` argument beats it. |
| `pause-work.destination` | `''` | MCP server or CLI the paused-work task goes to, such as `Todoist`, `Linear` or `gh`. A ticket tool gets a comment on the ticket. Empty means ask to use the one to-do or tracker tool the session has, else print the task. |
| `pause-work.project` | `''` | Project, list or team the task goes in. Empty means the tool's inbox or default. |
| `pause-work.due` | `tomorrow` | Due date of the task, in the words the tool takes. |
| `pause-work.labels` | `[]` | Labels added to the task. |
| `weekly-planning.destination` | `''` | Where the week plan goes: a folder when it starts with `/` or `~`, else an MCP server or CLI such as `Todoist` or `Notion`. Empty means print the plan. |
| `weekly-planning.source` | `''` | Tool and filter the tickets come from, such as `Linear: assigned to me, not done`. Empty means the session's tracker, open tickets assigned to the user. |
| `weekly-planning.workHours` | `09:00-18:00` | Work window of each day. |
| `weekly-planning.hoursPerPoint` | `4` | Hours one estimate point stands for. |
| `weekly-planning.maxTickets` | `2` | Most tickets in progress at the same time. |
| `plan-work.standard` | `''` | The team's planning standard: a path, a URL or `owner/repo@ref:path`. Empty means the standard bundled with `plan-work`. |
| `plan-work.lint` | `''` | Command that lints a plan against the standard. Empty means the bundled lint with the bundled standard, and no lint with a team standard. |
| `plan-work.team` | `''` | Tracker team or project new tickets go in. Empty means ask. |
| `plan-work.labels` | `{}` | Map from Kind or area to the tracker's label name. Empty writes no labels. |
| `plan-work.repos` | `[]` | Repos the work may touch, used to split sub-issues. Empty means take them from the sources. |
| `plan-work.featureFlags` | `false` | `true` puts every new Feature behind a flag, with a flag-off criterion, a turn-on criterion and a removal issue. `false` plans a flag only when a source asks for one. |
| `plan-work.flagEngine` | `''` | The flag tool the tickets name, such as a flag service or an env var. Empty writes "feature flag" and asks which tool. |
| `plan-work.design` | `required` | `required` makes every screen change carry a design link and screenshots, or a design ticket. `optional` also allows `- No design: <why>` in `## Design`, with no design ticket. |
| `plan-work.defaultMeasure` | `''` | A product signal the whole project shares, such as "share of freed slots that get rebooked". A Feature with no signal of its own may use it in Goal & measure. Empty means ask. |
| `plan-work.role` | `''` | `engineer` hands the new tickets to `plan-assembly-line` when planning ends; `other` stops there. Empty means ask once. |

## What the request says wins

A mode set in the file is only the default. A request that names a mode
overrides it: `--headless` or "headless" gives a headless run, "regular" or
"interactive" gives a regular one, "page", "visualize" or "verbose" gives
`better-code-review` its page. "Ask me first" or "just push it" overrides
`ship-pr.approvalGate`, and "draft" overrides `ship-pr.draft`. A driver that runs a skill in a stated mode,
the way `recipe-relay` runs `feature-recipe` as an interactive invocation,
counts as the request naming it.

## Reading it

To read a key: read the group's file in both places,
`cat .bosi-skills/<group>.md ~/.bosi-skills/<group>.md 2>/dev/null`, and take
the first that sets it. Read only the groups the skill uses, not the whole
folder. The same read gives the body: the skill's `## Guidance` and
`## Learnings`. A driver that runs a stage in a sub-agent reads that stage's file for it and
pastes the body under a `Stage rules:` line in the stage's prompt, after
`Project rules:`, so a stage's learnings reach it under the driver. A stage run
on its own reads its file itself, as its `## Stage rules` section says. A skill
that already names its keys, the order and the defaults need not open this
contract either. Expand a leading `~` to `$HOME`.
Log nothing when a default is used; log the file a value came from only when
the skill already keeps a decision log, such as a recipe card's `## Decisions`.

## Writing a learning

A learning is a rule a skill should follow next time, found by running it.
A driver (`assembly-line`, `recipe-relay`) reads the run's decision log only
after its last `learnings checked` line, and writes that line when it is done,
so a resumed run does not weigh the same events twice. The
factory skills write one when a run shows it: a stage that failed or went back
for a reason a rule would have prevented, or a person at a gate who corrected
what a stage did. A guess about what might help is not a learning.

1. **Sort the cause.** When the cause is a preference of this person or
   project, such as a folder, a tone or a team rule, write a learning as the
   steps below say. When it is a defect in the skill's own text or bundled
   script, one that would hit anyone who runs it, write no learning: put a
   **skill fix** in the run's report, under `Skill fixes` after the learnings,
   naming the file, what is wrong and the change you would make. The person
   decides whether to open an issue or make the change.
2. **Pick the file.** The learning goes in `.bosi-skills/<skill>.md` of the
   skill whose behaviour it changes, not of the skill that noticed it. It goes
   in the current folder's file when it holds for this project only, and in
   `~/.bosi-skills/` when it holds for every project. Make the file and the
   folder when they are missing, with only `## Guidance` and `## Learnings`.
3. **Read first.** Read the file's `## Guidance` and `## Learnings`. When an
   entry already says the same, write nothing. The failure came back anyway,
   so name the entry in the run's report as a learning that did not work, and
   propose moving it to `## Guidance` or turning it into a skill fix. When the
   new rule contradicts a learning, replace that line. When it contradicts `## Guidance`, write
   nothing and name the conflict in the run's report: a person settles it.
4. **Write one line** at the end of `## Learnings`:
   `- YYYY-MM-DD: <the rule, one sentence, as an order>. (<ticket>, <stage>)`.
   Name no secret, credential or customer data.
5. **Touch nothing else.** Never change the frontmatter or `## Guidance`.
6. **Report it.** Name each learning written, and its file, in the run's
   report, so a person can move it to `## Guidance` or delete it.
