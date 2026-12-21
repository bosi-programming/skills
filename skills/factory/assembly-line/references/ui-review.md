# UI review

Before dispatching the preceding `code`, check the ticket for a design image (`ui-review`'s section 1). With none, write `## UI Review` as `Verdict: inconclusive — no design image on the ticket`, log it as `line:`, and move on: no `code` takes screenshots and no reviewer starts. A rerun after a go-back does the same in one line.

With a design image, tell the latest `code` before it to screenshot into `{scratch}/ui-review/` once its checks pass: clear the folder, bring the change up the way the project does, screenshot every state the Acceptance Criteria name, then stop what it started. If it cannot, its summary says `none: <reason>`: the verdict is `inconclusive`, no reviewer starts, the reason goes on the card as `line:`, and the run moves on.

At the review step, only with a design and screenshots, load, read completely and execute `../../../quality/ui-review/SKILL.md` on the card in this session, handing it the project rules and the model `assembly-line.uiReviewerModel` names.
