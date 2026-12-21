# Sub-issue group

Run these sections only at the parent's sub-issue step. Sections 5 and 6 are in `../SKILL.md`.

## 3. Seat the cards

One card and one PR per sub-issue. Fill `## Sub-issues` first, one row per
sub-issue, then decide when each may start.

1. **Card.** Make each sub-issue's card as `../../assembly-line/SKILL.md` section 2
   says, with `task` set to the sub-issue identifier, but do not take the
   sub-issue yet: its line moves it to `assembly-line.startState` and assigns
   it in section 4, when it starts. When the service card
   holds a `## Contract`, add a `## Parent contract` section with the entries
   where this sub-issue is producer or consumer; with no `## Contract` write
   no `## Parent contract`. Its `## Interfaces` must match them, and its
   `plan-code` stage logs any difference to `## Decisions`.
2. **Branch.** Use the branch the tracker gives for the sub-issue, so the
   tracker links the PR to it. When the card starts, switch its repo's
   checkout to it: `git switch -c <branch> origin/<default branch>`, or off
   the blocker's branch when it stacks.
3. **When it starts.** A sub-issue starts when each of its blockers lets it:
   - **Same repo.** Sub-issues that share a repo run one at a time in that
     repo's checkout, in blocks order. A same-repo blocker lets it start once
     the blocker's card is finished and its branch pushed; the dependent's
     branch and PR stack on the blocker's branch, and `base` in its row is
     that branch. Two same-repo blockers that do not form a chain stop the run
     with `runStatus: needs-input`: there is no one branch to stack on.
   - **Other repo.** A blocker in another repo lets it start once the
     blocker's unblock note reaches it, as section 5 says. Sub-issues in
     different repos run in parallel.
   - No blocker: it starts at once, once its repo is free.

## 4. Cook the cards

Run each card through `../../assembly-line/SKILL.md` as written, on its own line
and in its repo's checkout, without its `merge`: the parent's line holds the
merge. When the sub-issue's line names `merge`, skip only that member (even inside `together`), keep the preceding stages and log
`restaurant: skipped merge` to the card's `## Decisions`. On top of
`assembly-line`:

- **Plating.** `prepare-pr` delivers one PR, no chunks, open and ready for
  review, never as a draft, from `{branch}` against base `{base}` (the default
  branch, or the blocker's branch when it stacks). Title starts with
  `{sub-issue id}`; the body names the sub-issue and the parent `{parent id}`.
  Put no closing word, such as `Closes` or `Fixes`, before an identifier: the
  parent's `merge` moves the sub-issue itself. Log it to `## Decisions` as
  `restaurant:`.
- **Review per PR.** `review-fix` runs for each PR the moment it is open, as
  its own background sub-agent. Never batch PRs into one review and never wait
  for other cards.
- **PR to sub-issue.** Each PR links to its own sub-issue, never to the
  parent; the parent gets links only through the `proof` stage's parent
  comment. After `prepare-pr`, check that the sub-issue shows the PR as an
  attachment; if not, attach the PR URL to it. Then move the sub-issue to `open-restaurant.implementedState` in place of
  `assembly-line.reviewState`, unless it is empty, and write the PR into its
  row.
- **Documentation** (`code-docs`). Tell the stage to skip `work-summary`; this
  session runs it once at the end, when `feature-recipe.runWorkSummary` says
  to. Tell it also to leave the tracker state alone: `merge` moves it to
  `open-restaurant.doneState`.
- **Lockfiles.** After a card changes a lockfile, do what the guidance's
  workspace entry says before the next card in that repo, or the `integrate`
  stage, starts.
- **Status.** When a card stops on `blocked` or `needs-input`, do not answer
  for it: mark its row, comment `## Blocked <id>` with the card's open
  question, and keep cooking every card that does not depend on it.

A card is finished when its PR's `review-fix` and the fixes it led to are
done. Mark the row `done`, then free the repo for the next card in it.
