# Headless mode

For `../SKILL.md` run with `--headless`. Steps 1 to 5 there still apply; this file says where they change.

For a caller with nobody to answer questions: another skill, a sub-agent, an
agent on a canvas. Start one with `--headless`, or say "headless" in the
request, or set `better-code-review.defaultMode` to `headless`. A headless run never asks; where the steps would ask, it takes
the default below.

- **No fixed point given:** use the merge base of `HEAD` and the default
  branch, `git merge-base HEAD origin/<default branch>`.
- **Bad ref or empty diff:** return one line, `review not run: <reason>`, and
  stop.
- **No spec found** by step 2's first three sources: skip the Spec axis and
  report "no spec available". A spec the caller passes counts as step 2's
  second source.
- **Nothing to test:** when the diff touches no test file and changes no
  behaviour, skip the Tests axis and report "no tests to review".
- **Step 5 still runs**, checks and probes included. Every finding is read
  at its source, and run where step 5 says, before it goes out.
- **No HTML.** Skip steps 6 and 7, even if the request says verbose or asks
  for a picture.

The result is the whole reply, one block per finding, Spec first, then Standards, then Tests:

```
<axis: Spec | Standards | Tests> · <kind> · <file:line>
What: <the problem, one or two lines>
Fix: <the change that settles it>
Verified: ran | read | no — <what was not run or read>
```

`<kind>` is `hard` or `judgement call` for Standards; `missing`,
`scope creep` or `wrong` for Spec; and `hard`, `judgement call` or
`missing test` for Tests. Close with three lines:

```
Reviewed: <sha> on <branch>
Totals: Spec <n>, Standards <n>, Tests <n>
Not verified: <one gap per line, or none>
```

Print nothing else: no greeting, no summary, no per-axis winner. A caller
parses the blocks, and prose between them is what breaks that.
