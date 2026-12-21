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


check_rule = check_all


skill = read(SKILL_MD)
readme = read(README)

check("skill-exists", SKILL_MD.exists(), f"{SKILL_MD} missing")

frontmatter = re.match(r"^---\n(.*?)\n---\n", skill, re.DOTALL)
fields = dict(re.findall(r"^(\w+): (.+)$", frontmatter.group(1), re.MULTILINE)) if frontmatter else {}
check("frontmatter-name", fields.get("name") == "assembly-line", f"name is {fields.get('name')!r}")
check("frontmatter-description", len(fields.get("description", "")) > 40, "description missing or too short")

check_all("input-is-ticket", block(skill, "## Input", r"^## "), "`open-restaurant`")
check_all(
    "reads-settings",
    block(skill, "## Settings", r"^## "),
    "`assembly-line.codingModel`",
    "`assembly-line.routineModel`",
    "`assembly-line.uiReviewerModel`",
    "`assembly-line.startState`",
    "`assembly-line.reviewState`",
    "`assembly-line.doneState`",
    "`assembly-line.runLog`",
    "`assembly-line.lineFile`",
    "`feature-recipe.cardsDir`",
    "`../../foundations/setup/references/config.md`",
    "cat .bosi-skills/assembly-line.md ~/.bosi-skills/assembly-line.md 2>/dev/null",
    "`.bosi-skills/assembly-line.md`",
    "`.bosi-skills/recipe-relay.md`",
)
check("no-whole-config-read", SKILL_MD.exists() and "read `../../foundations/setup/references/config.md`" not in flatten(skill),
      "SKILL.md missing or reads the whole config.md")

line = block(skill, "## 1. Read the line", r"^## ")
check_all("reads-line-comment", line, "`assembly-line/1`", "`./references/line-format.md`", "`ticket`")
check_all(
    "validates-first",
    line,
    "`$SKILL_DIR/scripts/validate-line.py`",
    "`{scratch}/line.json`",
    '`"valid"`',
)
check_all("no-line-stops", line, "`plan-assembly-line`")
check_all("reads-line-file", line, "`assembly-line.lineFile`", "`{ticket}`", "`{cardsDir}`")
check_all("expands-saved-line", line, "`from`", '`"line"`')
check_all("sub-issue-group-stops", line, '`{"group": "sub-issues"}`', "`open-restaurant`")

card = block(skill, "## 2. Find or make the card", r"^## ")
check_all("card-through-phase-0", card, "`../feature-recipe/phases/phase-0-start.md`", "`runMode`")
check_all("links-to-comment", card)
check_all("start-state", card, "`assembly-line.startState`", "`me`", "`line: started`")

run = block(skill, "## 3. Run each stage", r"^## ")
check_all("own-sub-agent", run, "`general-purpose`")
check_all(
    "stage-prompt",
    block(skill, "### Stage prompt", r"^##"),
    "`## Headless`",
    "`line:`",
    "`Verdict:`",
    "`## Open Questions`",
    "`runStatus`",
    "`with`",
    "100 words",
)
check_rule("stage-prompt-rule", block(skill, "### Stage prompt", r"^##"), "never merge")
check_all(
    "stage-prompt-next-stage",
    block(skill, "### Stage prompt", r"^##"),
    "`Next stage: <stage>`",
    "`code-docs`",
)
check_all(
    "stage-prompt-no-step-lines",
    block(skill, "### Stage prompt", r"^##"),
    "never write a `line: step` or a `line: return` line",
)
check_all("routine-model", run, "`assembly-line.routineModel`", "`prepare-pr`", "`code-docs`")
check_all("review-state", run, "`assembly-line.reviewState`")
check_rule("review-state-rule", run, "never as a draft")
check_all("ui-review-pointer", block(skill, "### UI review", r"^##"), "`./references/ui-review.md`")
check_all("ui-review-stage", read(SKILL / "references" / "ui-review.md"),
          "`../../../quality/ui-review/SKILL.md`", "`{scratch}/ui-review/`", "`assembly-line.uiReviewerModel`", "`inconclusive`")
check_all("review-fix-stage", block(skill, "### Review and fix", r"^##"),
          "`../../quality/review-fix/SKILL.md`", "`assembly-line.codingModel`", "`assembly-line.routineModel`")
check_all("prepare-pr-skips-ci-wait", run, "skip its section 5")
check_all("single-review-owner", run, "`Review owner: review-fix`", "`small-fix`", "`threads-open`")
code_review = block(read(SKILL.parent / "code" / "SKILL.md"), "## 5. Run the review", r"^## ")
check_all("code-honors-review-owner", code_review, "`Review owner: review-fix`", "`## Quality Gate Results`")
check_all(
    "ci-after-review",
    block(skill, "### Review and fix", r"^##"),
    "`prepare-pr`'s section 5",
    "`assembly-line.codingModel`",
)
check_all("security-review-in-session", run, "`judge`, `ui-review`, `security-review` and `review-fix`")
check_all("security-review-run-log", block(skill, "### Run log", r"^##"),
          "`judge`, `ui-review`, `security-review` and `review-fix`", "`--tokens`")
gates = block(skill, "### Gates", r"^##")
check_all(
    "gates",
    gates,
    "`gate: human`",
    "`runStatus: gate`",
    "`## Open Questions`",
    "`design-gate`",
    "verdict `changes`",
    "latest `plan-code`",
)
check_all("done-state", gates, "`assembly-line.doneState`", "`open-restaurant.doneState`")
go_back = read(SKILL / "references" / "go-back.md")
check_all("go-back-pointer", block(skill, "## 4. Go back on a failing verdict", r"^## "),
          "`./references/catalog.json`", "`return`", "`./references/go-back.md`")
check_all(
    "go-back",
    go_back,
    "`./catalog.json`",
    "`return`",
    "`limit`",
    "`past`",
    "`needs-input`",
    "`human`",
)
check_all("next-stage", block(skill, "## 5. Move to the next stage", r"^## "))
check_all(
    "step-lines-driver-only",
    block(skill, "## 5. Move to the next stage", r"^## "),
    "only writer of `line: step` and `line: return` lines",
    "one `line: step` line per step",
)
check_all(
    "stop-conditions",
    block(skill, "## 6. Stop conditions", r"^## "),
    "`blocked`",
    "`needs-input`",
    "`runStatus: gate`",
)
check_all("run-log-kind", line, "`kind`", "`## Bug report`", "`## Why this shape`", "`## Design deliverable`",
          "`## Before → after`")
check_all(
    "run-log",
    block(skill, "### Run log", r"^##"),
    "`$SKILL_DIR/scripts/run-log.py`",
    "`assembly-line.runLog`",
    "`--log`",
    "`startedAt`",
    "`loops`",
    "`tokens`",
    "`changedBy`",
    "`null`",
)
check_all(
    "line-board",
    block(read(SKILL / "references" / "queue.md"), "## Line board", r"^## "),
    "`$SKILL_DIR/scripts/board.py`",
    "`feature-recipe.cardsDir`",
    "`assembly-line.runLog`",
    "`--cards`",
    "`--log`",
)
check_all(
    "applies-signals",
    block(skill, "## 5. Move to the next stage", r"^## "),
    "`$SKILL_DIR/scripts/apply-signals.py`",
    "`## Signals`",
    "`--done`",
    "`./references/signals.json`",
    "`## Decisions`",
    "`line: signal`",
    '`"rejected"`',
    '`"applied"`',
)
check_rule("applies-signals-rule", block(skill, "## 5. Move to the next stage", r"^## "), "no approval")
check_all(
    "signal-rows-doc",
    block(read(SKILL / "references" / "stage-spec.md"), "## Signal rows", r"^## "),
    "`signal`",
    "`raisedBy`",
    "`add`",
    "`remove`",
    "`where`",
    "`judge`",
    "`merge`",
    "`gate: human`",
)
check_all(
    "template-signals",
    block(read(REPO / "skills" / "factory" / "feature-recipe" / "references" / "recipe-card-template.md"),
                "## Signals", r"^## "),
)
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
check_all("readme-saved-line", block(readme, "### assembly-line", r"^### "), "`from`")
check_all("readme-signals", block(readme, "### assembly-line", r"^### "), "`## Signals`", "`signals.json`")
check_all("readme-validate-apply", block(readme, "## Validate a change", r"^## "),
          "skills/factory/assembly-line/scripts/test_apply_signals.py")
check_all("readme-run-log", block(readme, "### assembly-line", r"^### "),
          "`runs.jsonl`", "`assembly-line.runLog`", "`run-log.py`")
check_all("readme-validate-run-log", block(readme, "## Validate a change", r"^## "),
          "skills/factory/assembly-line/scripts/test_run_log.py")
check_all(
    "readme-line-board",
    block(readme, "### assembly-line", r"^### "),
    "`board.py`",
    "`feature-recipe.cardsDir`",
)
check_all("readme-validate-board", block(readme, "## Validate a change", r"^## "),
          "skills/factory/assembly-line/scripts/test_board.py")
check_all("config-names-section", read(CONFIG_MD), "`.bosi-skills/assembly-line.md`")
learnings = block(skill, "## 8. Learnings", r"^## ")
check_all(
    "writes-learnings",
    learnings,
    "`## Learnings`",
    "`../../foundations/setup/references/config.md`",
    "## Writing a learning",
    "`line: return`",
    "`line: gate answer`",
)
check_all("learnings-checked-mark", learnings, "`line: learnings checked`")
check_all(
    "stage-rules",
    block(skill, "### Stage prompt", r"^##"),
    "`.bosi-skills/<stage>.md`",
    "`Stage rules:`",
    "after `Project rules:`",
)
check_all("stage-rules-in-session", run, "`judge`, `ui-review`, `security-review` and `review-fix`", "their own `Stage rules:`")
check_all(
    "return-reason",
    go_back,
    "`line: return <stage> <verdict> -> <to> (<k>/<limit>): <reason>`",
)
check_all("gate-answer", gates, "`line: gate answer <stage>: <answer>`")

auto_input = block(skill, "## Input", r"^## ")
check_all("auto-input", auto_input, "`--auto`", "`--no-auto`")
check_all("auto-resume-keeps-mode", auto_input, "`line: auto gates")
auto_gates = block(skill, "### Auto gates", r"^##")
check_all("auto-prompt", auto_gates, "`Auto gates: on`", "`merge`")
check_all(
    "auto-past-human",
    go_back,
    "`past: human`",
    "`stop`",
)
check_all("auto-failed-merge", auto_gates)
check_all(
    "auto-no-recommendation-stops",
    go_back,
    "`stop`",
    "`needs-input`",
)
check_all("auto-under-restaurant", auto_gates, "`open-restaurant`")

queue_input = block(skill, "## Input", r"^## ")
check_all("queue-input", queue_input, "`./references/queue.md`")
queue = read(SKILL / "references" / "queue.md") if (SKILL / "references" / "queue.md").exists() else ""
check_all("queue-reads-all-lines", queue)
check_all("queue-own-run", queue, "sections 1 to 7", "close-down")
check_all("queue-goes-on", queue, "`blocked`", "`needs-input`", "`runStatus: gate`")
check_all("queue-skips-dependents", queue, "`line: queue skipped")
check_all("queue-log", queue, "`line: queue <i>/<n>")
check_all("queue-report", queue)
check_all("queue-auto-mode", queue)
check_all("readme-queue", block(readme, "### assembly-line", r"^### "))

check_all("log-step-format", block(skill, "## 5. Move to the next stage", r"^## "), "`line: step <n>/<total> <stage> <verdict>`")
check_all("log-return-format", go_back, "`line: return <stage> <verdict> -> <to> (<k>/<limit>): <reason>`")
check_all("log-gate-answer-format", block(skill, "### Gates", r"^##"), "`line: gate answer <stage>: <answer>`")
check_all("learnings-read-logs", block(skill, "## 8. Learnings", r"^## "), "`line: return`", "`line: gate answer`", "`line: learnings checked`")

width = max(len(name) for name, _, _ in results)
for name, ok, detail in results:
    out = f"{'PASS' if ok else 'FAIL'}  {name.ljust(width)}"
    if detail and not ok:
        out += f"  {detail}"
    print(out)

failed = [name for name, ok, _ in results if not ok]
print(f"\n{len(results) - len(failed)}/{len(results)} checks passed")
sys.exit(1 if failed else 0)
