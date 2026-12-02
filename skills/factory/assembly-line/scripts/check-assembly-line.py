#!/usr/bin/env python3
import json
import re
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
REPO = SKILL.parents[2]
SKILL_MD = SKILL / "SKILL.md"
README = REPO / "README.md"
CATALOG = SKILL / "references" / "catalog.json"
CONFIG_MD = REPO / "skills" / "foundations" / "setup" / "references" / "config.md"

PRIVATE = ["~/dev/", "aopost", "felipe", "linear-server", "goto-", "cw new", "controller", "ao-adr"]

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))


def read(path):
    return path.read_text() if path.exists() else ""


def flatten(text):
    return " ".join(text.split()).lower()


def block(text, start, stop_pattern):
    begin = text.find(start)
    if begin < 0:
        return ""
    rest = text[begin + len(start):]
    stop = re.search(stop_pattern, rest, re.MULTILINE)
    return rest[:stop.start()] if stop else rest


def check_all(name, text, *phrases):
    lowered = flatten(text)
    missing = [phrase for phrase in phrases if phrase.lower() not in lowered]
    check(name, not missing, f"missing: {missing}" if missing else "")


skill = read(SKILL_MD)
readme = read(README)

check("skill-exists", SKILL_MD.exists(), f"{SKILL_MD} missing")

frontmatter = re.match(r"^---\n(.*?)\n---\n", skill, re.DOTALL)
fields = dict(re.findall(r"^(\w+): (.+)$", frontmatter.group(1), re.MULTILINE)) if frontmatter else {}
check("frontmatter-name", fields.get("name") == "assembly-line", f"name is {fields.get('name')!r}")
check("frontmatter-description", len(fields.get("description", "")) > 40, "description missing or too short")

check_all("input-is-ticket", block(skill, "## Input", r"^## "), "ticket id", "`open-restaurant`")
check_all("reads-settings", block(skill, "## Settings", r"^## "),
          "`assembly-line.codingModel`", "`assembly-line.routineModel`", "`assembly-line.uiReviewerModel`",
          "`assembly-line.reviewState`", "`assembly-line.doneState`", "`assembly-line.runLog`", "`assembly-line.lineFile`", "`feature-recipe.cardsDir`", "`../../foundations/setup/references/config.md`",
          "cat .bosi-skills/assembly-line.md ~/.bosi-skills/assembly-line.md 2>/dev/null", "`.bosi-skills/assembly-line.md`", "`.bosi-skills/recipe-relay.md`", "Project rules:")
check("no-whole-config-read", SKILL_MD.exists() and "read `../../foundations/setup/references/config.md`" not in flatten(skill),
      "SKILL.md missing or reads the whole config.md")

line = block(skill, "## 1. Read the line", r"^## ")
check_all("reads-line-comment", line, "`assembly-line/1`", "created last", "`./references/line-format.md`", "`ticket`")
check_all("validates-first", line, "`$SKILL_DIR/scripts/validate-line.py`", "`{scratch}/line.json`", '`"valid"`',
          "before any stage runs", "names the missing stage")
check_all("no-line-stops", line, "no line comment", "`plan-assembly-line`", "writes nothing")
check_all("reads-line-file", line, "`assembly-line.lineFile`", "line file", "`{ticket}`", "`{cardsDir}`",
          "the file wins", "no line file")
check_all("expands-saved-line", line, "`from`", '`"line"`', "expanded line")
check_all("sub-issue-group-stops", line, '`{"group": "sub-issues"}`', "`open-restaurant`")

card = block(skill, "## 2. Find or make the card", r"^## ")
check_all("card-through-phase-0", card, "`../feature-recipe/phases/phase-0-start.md`", "interactive invocation",
          "`runMode`", "the line routes")
check_all("links-to-comment", card, "link to the line comment", "path of the line file")

run = block(skill, "## 3. Run each stage", r"^## ")
check_all("own-sub-agent", run, "own sub-agent", "`general-purpose`", "in this session")
check_all("stage-prompt", block(skill, "### Stage prompt", r"^##"),
          "`## Headless`", "`line:`", "`Verdict:`", "never merge", "`## Open Questions`", "`runStatus`", "`with`",
          "100 words")
check_all("stage-prompt-next-stage", block(skill, "### Stage prompt", r"^##"),
          "`Next stage: <stage>`", "`code-docs`", "the last step gets no such line")
check_all("stage-prompt-no-step-lines", block(skill, "### Stage prompt", r"^##"),
          "never write a `line: step` or a `line: return` line", "the driver writes them")
check_all("routine-model", run, "`assembly-line.routineModel`", "`prepare-pr`", "`code-docs`")
check_all("review-state", run, "`assembly-line.reviewState`", "ready for review", "never as a draft")
check_all("ui-review-stage", block(skill, "### UI review", r"^##"),
          "`../../quality/ui-review/SKILL.md`", "`{scratch}/ui-review/`", "`assembly-line.uiReviewerModel`", "`inconclusive`")
check_all("review-fix-stage", block(skill, "### Review and fix", r"^##"),
          "`../../quality/review-fix/SKILL.md`", "`assembly-line.codingModel`", "`assembly-line.routineModel`")
check_all("prepare-pr-skips-ci-wait", run, "skip its section 5", "returns once the pr is open")
check_all("ci-after-review", block(skill, "### Review and fix", r"^##"), "waits for ci", "`prepare-pr`'s section 5", "`assembly-line.codingModel`")
check_all("security-review-in-session", run, "`judge`, `ui-review`, `security-review` and `review-fix`", "in this session")
check_all("security-review-run-log", block(skill, "### Run log", r"^##"),
          "`judge`, `ui-review`, `security-review` and `review-fix`", "`--tokens`")
gates = block(skill, "### Gates", r"^##")
check_all("gates", gates, "`gate: human`", "`runStatus: gate`", "`## Open Questions`", "in chat", "approv",
          "`design-gate`", "line continues", "verdict `changes`", "latest `plan-code`")
check_all("done-state", gates, "`assembly-line.doneState`", "`open-restaurant.doneState`")
check_all("go-back", block(skill, "## 4. Go back on a failing verdict", r"^## "),
          "`./references/catalog.json`", "`return`", "`limit`", "`past`", "latest", "line: return", "`needs-input`",
          "`human`")
check_all("next-stage", block(skill, "## 5. Move to the next stage", r"^## "),
          "line: step", "without waiting", "one line per stage")
check_all("step-lines-driver-only", block(skill, "## 5. Move to the next stage", r"^## "),
          "only writer of `line: step` and `line: return` lines", "one `line: step` line per step",
          "not again")
check_all("stop-conditions", block(skill, "## 6. Stop conditions", r"^## "),
          "`blocked`", "`needs-input`", "`runStatus: gate`", "report the open question to the user",
          "never merely because")
check_all("run-log-kind", line, "`kind`", "`## Bug report`", "`## Why this shape`", "`## Design deliverable`",
          "`## Before → after`")
check_all("run-log", block(skill, "### Run log", r"^##"),
          "`$SKILL_DIR/scripts/run-log.py`", "`assembly-line.runLog`", "`--log`", "every stage run", "`startedAt`",
          "`loops`", "`tokens`", "`changedBy`", "`null`", "line: run-log failed", "never stops the run")
check_all("line-board", block(skill, "### Line board", r"^##"),
          "`$SKILL_DIR/scripts/board.py`", "`feature-recipe.cardsDir`", "`assembly-line.runLog`", "`--cards`", "`--log`",
          "after each step", "more than one ticket", "line: board failed", "never stops the run")
check_all("applies-signals", block(skill, "## 5. Move to the next stage", r"^## "),
          "`$SKILL_DIR/scripts/apply-signals.py`", "`## Signals`", "`--done`", "`./references/signals.json`",
          "no approval", "line comment", "rewrite the line file", "`## Decisions`", "`line: signal`", '`"rejected"`', '`"applied"`')
check_all("signal-rows-doc",
          block(read(SKILL / "references" / "stage-spec.md"), "## Signal rows", r"^## "),
          "`signal`", "`raisedBy`", "`add`", "`remove`", "`where`", "`judge`", "`merge`", "`gate: human`",
          "<signal> — <stage> — <evidence>")
check_all("template-signals",
          block(read(REPO / "skills" / "factory" / "feature-recipe" / "references" / "recipe-card-template.md"),
                "## Signals", r"^## "),
          "<signal> — <stage> — <evidence>")
check("no-headless-mode", SKILL_MD.exists() and "runmode: headless" not in flatten(skill),
      "SKILL.md missing or sets runMode: headless")
check("no-skill-dir-var", SKILL_MD.exists() and "${CLAUDE_SKILL_DIR}" not in skill,
      "SKILL.md missing or names ${CLAUDE_SKILL_DIR}")

broken = [target for target in sorted(set(re.findall(r"`(\.{1,2}/[^`\s]+\.md)`", skill)))
          if not (SKILL / target).resolve().exists()]
check("links-resolve", SKILL_MD.exists() and not broken, f"broken: {broken}")

leaks = [word for word in PRIVATE if word in skill.lower()]
check("private-free", SKILL_MD.exists() and not leaks, f"private content: {leaks}")

try:
    ui_fail = json.loads(read(CATALOG) or "{}")["stages"]["ui-review"]["return"]["fail"]
except (ValueError, KeyError, TypeError):
    ui_fail = None
check("catalog-ui-limit", ui_fail == {"to": "code", "limit": 2, "past": "needs-input"},
      "catalog.json ui-review return.fail must be to code, limit 2, past needs-input")

check("readme-section", re.search(r"^### assembly-line$", readme, re.MULTILINE), "README has no ### assembly-line")
check_all("readme-validate-command", block(readme, "## Validate a change", r"^## "),
          "skills/factory/assembly-line/scripts/check-assembly-line.py")
check_all("readme-saved-line", block(readme, "### assembly-line", r"^### "), "saved line", "`from`")
check_all("readme-signals", block(readme, "### assembly-line", r"^### "), "`## Signals`", "`signals.json`")
check_all("readme-validate-apply", block(readme, "## Validate a change", r"^## "),
          "skills/factory/assembly-line/scripts/test_apply_signals.py")
check_all("readme-run-log", block(readme, "### assembly-line", r"^### "),
          "`runs.jsonl`", "`assembly-line.runLog`", "`run-log.py`")
check_all("readme-validate-run-log", block(readme, "## Validate a change", r"^## "),
          "skills/factory/assembly-line/scripts/test_run_log.py")
check_all("readme-line-board", block(readme, "### assembly-line", r"^### "),
          "`board.py`", "`feature-recipe.cardsDir`", "bottleneck")
check_all("readme-validate-board", block(readme, "## Validate a change", r"^## "),
          "skills/factory/assembly-line/scripts/test_board.py")
check_all("config-names-section", read(CONFIG_MD), "`.bosi-skills/assembly-line.md`")
learnings = block(skill, "## 8. Learnings", r"^## ")
check_all("writes-learnings", learnings, "`## Learnings`", "`../../foundations/setup/references/config.md`",
          "## Writing a learning", "`line: return`", "`line: gate answer`", "report")
check_all("learnings-checked-mark", learnings, "`line: learnings checked`", "after the last", "even when it writes nothing")
check_all("stage-rules", block(skill, "### Stage prompt", r"^##"), "`.bosi-skills/<stage>.md`", "`Stage rules:`", "after `Project rules:`", "No body means no stage rules")
check_all("stage-rules-in-session", run, "`judge`, `ui-review`, `security-review` and `review-fix`", "their own `Stage rules:`")
check_all("return-reason", block(skill, "## 4. Go back on a failing verdict", r"^## "), "`line: return <stage> <verdict> -> <to> (<k>/<limit>): <reason>`", "one line")
check_all("gate-answer", gates, "`line: gate answer <stage>: <answer>`", "word for word", "before the stage resumes")

auto_input = block(skill, "## Input", r"^## ")
check_all("auto-input", auto_input, "`--auto`", "`--no-auto`", "standalone")
check_all("auto-resume-keeps-mode", auto_input, "resume", "keeps the mode", "`line: auto gates")
auto_gates = block(skill, "### Auto gates", r"^##")
check_all("auto-prompt", auto_gates, "`Auto gates: on`", "`merge`", "this session")
check_all("auto-past-human", block(skill, "## 4. Go back on a failing verdict", r"^## "), "`past: human`", "recommendation", "`stop`")
check_all("auto-failed-merge", auto_gates, "failed merge", "never retries")
check_all("auto-no-recommendation-stops", block(skill, "## 4. Go back on a failing verdict", r"^## "), "no stated recommendation", "`stop`", "`needs-input`", "past limit took stop")
check_all("auto-under-restaurant", auto_gates, "`open-restaurant`", "caller's choice")

queue_input = block(skill, "## Input", r"^## ")
check_all("queue-input", queue_input, "one or more ticket ids", "one after another", "order given")
queue = block(skill, "### Several tickets", r"^##")
check_all("queue-reads-all-lines", queue, "every ticket's line", "before the first", "left out of the queue")
check_all("queue-own-run", queue, "own card", "sections 1 to 7", "close-down")
check_all("queue-goes-on", queue, "next ticket", "`blocked`", "`needs-input`", "`runStatus: gate`")
check_all("queue-skips-dependents", queue, "blocked by", "skipped", "`line: queue skipped")
check_all("queue-log", queue, "`line: queue <i>/<n>")
check_all("queue-report", queue, "one report", "each ticket", "end state")
check_all("queue-auto-mode", queue, "same mode", "every ticket")
check_all("readme-queue", block(readme, "### assembly-line", r"^### "), "several tickets", "one after another")

width = max(len(name) for name, _, _ in results)
for name, ok, detail in results:
    out = f"{'PASS' if ok else 'FAIL'}  {name.ljust(width)}"
    if detail and not ok:
        out += f"  {detail}"
    print(out)

failed = [name for name, ok, _ in results if not ok]
print(f"\n{len(results) - len(failed)}/{len(results)} checks passed")
sys.exit(1 if failed else 0)
