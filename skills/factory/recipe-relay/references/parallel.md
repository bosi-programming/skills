# Cooking in parallel

Tests and code get written at the same time, by agents that cannot shape one
to the other. Run the units below in order, every time Cooking comes up, even
when the task touches one repo. Run each test writer, code writer and fix
agent on the model `recipe-relay.codingModel` names, default `''`.

1. **Interfaces.** Section 4 of `plan-code` writes `## Interfaces` to the card
   before either writer starts: for each repo the plan touches, the public
   names, their signatures and the files they live in. Both writers code to
   that section and nothing else. A plan too vague to name them stops the run
   with `runStatus: needs-input`. A card resumed at Cooking with no such
   section gets one sub-agent that runs that section of `plan-code`.
2. **Writers.** For each repo, spawn its test writer and its code writer at
   the same time, both on the same branch and worktree the code runs from: the
   repo's own checkout, on `{branch}`. Start every
   pair before waiting on any of them. Each writer commits only the files it
   wrote, with `git commit -- <paths>`, which leaves out anything the other writer
   has staged, and retries a commit that hits `index.lock`.
   - The **test writer** loads `test` (`../../test/SKILL.md`) with the section 2
     prompt, limited to its repo. It reads the Acceptance Criteria, Testing
     Strategy, `## TDD Test Mapping` and `## Interfaces`, and never sees the
     code: it opens no file the code writer touches. It writes and runs the
     tests and confirms they fail; an import error for a name
     that does not exist yet counts as a fail. It commits and marks each case
     written in `## TDD Test Mapping`. A test that already passes gets logged
     to `## Decisions` as `relay:`, with its name; the writer leaves it in and
     carry on. It stops after `test`'s section 3.
   - The **code writer** loads `code` (`../../code/SKILL.md`) with the section 2
     prompt, limited to its repo, and runs it as its _Beside test_ section
     says. It reads the Solution, Implementation Plan, Config changes and
     `## Interfaces`, and never sees the tests: it opens no test file. It
     writes the code and commits, without adding tests or running them.
3. **Fix and taste.** Apply _UI review_ in `../SKILL.md` before prompting the fix agent. Once both writers of every repo return, one sub-agent
   loads `code` (`../../code/SKILL.md`) again, with the section 2 prompt, on
   `{branch}`. It starts at
   step 2 of `code`'s section 2: run the tests, make the red ones pass by
   fixing the code, not the test, unless the test contradicts `## Interfaces`
   or the Acceptance Criteria. Then it runs the rest of `code`. Add
   `Review owner: review-fix` to its prompt so it will skip `code`'s section 5:
   section 5 of `../SKILL.md` runs the one review. With no
   review to lean on, `code`'s project checks stay its hard gate.
