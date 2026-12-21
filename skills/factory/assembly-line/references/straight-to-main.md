# Straight to main

With `assembly-line.delivery` `main`, `prepare-pr` and `merge` start no sub-agent; this session does their work in a few commands:

- `prepare-pr`: `git push origin HEAD:<default branch>` (never force); write `## PR` as `- Compare (no PR): <compare URL base..HEAD>` with `card.py write`, set `prUrl` to that URL and `status` to `pr-created`, move the ticket to `assembly-line.reviewState`, and take verdict `done`. A rejected push is `blocked`.
- `review-fix` reviews the pushed range in place of a PR.
- `merge`: check CI on the default branch at `HEAD` (`gh run list --branch <default branch> --limit 1`, waited on once); green writes `## Merge` (`- Merged: already on <default branch> at <sha>`), moves the ticket to `assembly-line.doneState` and takes `merged`; red or no run stops at the gate as `merge` would.
