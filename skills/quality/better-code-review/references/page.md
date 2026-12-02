# The review page

Steps 6 and 7 of `../SKILL.md`, for a review in `page` mode. A headless run
never reads this file.

### 6. Write the review JSON

You write the findings; `render_page.py` owns the layout, the order, the counts,
the escaping and the code excerpts. Write the aggregate from step 5 to
`<scratch>/review.json`, in this shape:

```json
{
  "repo": "org/name", "pr": 123, "ref": "branch when there is no PR", "prUrl": "...", "issueKey": "ABC-1", "issueUrl": "...",
  "state": "merged", "prefix": "feat(cart):", "title": "the change in one line",
  "spec": {
    "skipped": null,
    "defects": [<spec finding>], "partial": [<spec finding>], "notes": [<spec finding>],
    "criteria": [{"id": "AC1", "name": "short name", "status": "met|partial|unmet", "body": "evidence, `file:line`"}],
    "scope": {"verdict": "one line on creep", "commits": [{"sha": "...", "subject": "...", "why": "...", "creep": false}]}
  },
  "standards": {"hard": [<finding>], "flagged": [<finding>], "judgement": [<finding>]},
  "tests": {"skipped": null, "hard": [<finding>], "missing": [<finding>], "judgement": [<finding>]},
  "cross": "only when two axes contradict each other",
  "notVerified": [{"title": "...", "missing": "...", "notRun": "...", "claimed": "...", "settle": "..."}]
}
```

A finding is `{"title", "sections": [{"heading", "body"}], "rule"}`, where
`rule` is `{"doc", "line", "text"}` for a written standard and absent for a
smell. A spec finding also needs `user`. `skipped` holds the reason an axis did
not run; leave out what has nothing in it. Text is plain; wrap code and every
`file:line` in backticks, and each `file:line` becomes a link to its excerpt.

What the script cannot write for you:

- **Titles carry the finding.** Every card ships shut, so for most readers the
  title is the finding. `An empty partner override now blanks the sentence,
  and one partner already ships one` works; `Empty string handling` does not.
  No `file:line` in a title.
- **`user` is about a person at a screen**, not the code: who sees what, on
  which screen, instead of what. When nobody is affected today, say so first,
  then what it costs later. Ground it like any claim: a named partner needs a
  config that names it. No "could potentially affect some users".
- **Section headings name what the section does**, in sentence case: `What
  happens now`, `A config already does this`, `The fix`, `Why it is amber and
  not red`. Use as many as the finding needs.
- **Criteria names are short**, so `AC4 · partner override wins` reads as the
  verdict without opening it.
- **`notVerified`** holds each claim you could not verify and each check you
  did not run, with a one-line title naming the gap and `settle` naming the
  file to read, the command to run or the person to ask. Where a gap sits under
  one finding, say which. An empty list is rare enough to doubt: a review that
  ran no tests has at least one entry.

### 7. Open the page

Run `$SKILL_DIR/scripts/render_page.py`, where `$SKILL_DIR` is this skill's
folder, from the repository under review, with `--base` set to the fixed point:

```bash
python3 "$SKILL_DIR/scripts/render_page.py" <scratch>/review.json --repo . --base <fixed point> --out <scratch>
```

`<scratch>` is the session scratchpad, else `.scratch/` in the repo root. The
script prints the report path and the companion code page path. Exit 2 means
it refused the JSON and names the field: fix it and run again. A `file:line`
outside this checkout stays unlinked and is listed on the code page.

Open the report with the platform's opener: `open` on macOS, `xdg-open` on
Linux, `start "" "<path>"` on Windows. If the opener does not report success,
print the `file://` URL and say the page is written but not opened.

Reply with the `file://` URL and the per-axis tallies. Add only each
`notVerified` title, and which standards you read or tooling you skipped when
that changes what the reader should do. No summary of the findings.
