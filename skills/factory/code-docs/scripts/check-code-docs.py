#!/usr/bin/env python3
import re
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
REPO = SKILL.parents[2]
SKILL_MD = SKILL / "SKILL.md"
README = REPO / "README.md"
OLD = REPO / "skills" / "factory" / "feature-recipe" / "phases" / "phase-6-documentation.md"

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
check("frontmatter-name", fields.get("name") == "code-docs", f"name is {fields.get('name')!r}")
check("frontmatter-description", len(fields.get("description", "")) > 40, "description missing or too short")

check_all("input-is-work-card", block(skill, "## Input", r"^## "),
          "work card", "`../feature-recipe/phases/phase-0-start.md`", "`## PR`")
check("no-recipe-card-wording", SKILL_MD.exists() and "recipe card" not in flatten(skill), "SKILL.md missing or still says recipe card")

check_all(
    "lists-card-fields", block(skill, "## Output", r"^## "),
    "`## Decisions`", "`phase`", "`phasesCompleted`", "`status`", "`lastTouched`", "`code-docs`",
)
check_all("writes-stage-name", skill, "`phase: 'code-docs'`", "`status: 'delivered'`")

check_all("reads-settings", block(skill, "## Settings", r"^## "),
          "`feature-recipe.docsDestination`", "`feature-recipe.runWorkSummary`")
check_all("runs-work-summary", skill, "`work-summary`")
check("ends-without-menu", "Don't offer a New session / Continue menu" in skill, "the stage must end without a New session / Continue menu")

headless = block(skill, "## Headless", r"^## ")
check_all("keeps-headless", headless, "`runNext: code-docs`", "unattended:", "unattended: work-summary skipped",
          "`runStatus: terminal`", "### Ending a run")
check_all("terminal-only-when-last", block(skill, "### Ending a run", r"^## "),
          "`Next stage:`", "leave `status`, `runStatus`, `runNext` and `runQuestion` as they are",
          "`runStatus: terminal`", "only when the prompt holds no `Next stage:` line")
check_all("output-status-when-last", block(skill, "## Output", r"^## "), "`Next stage:`",
          "only when the prompt holds no `Next stage:` line")
check_all("close-out-status-when-last", block(skill, "## 3. Close out", r"^## "), "`Next stage:`",
          "only when the prompt holds no `Next stage:` line")
check_all("headless-logs-docs-skip", headless, "unattended: docs skipped")
check_all("settings-names-none", block(skill, "## Settings", r"^## "), "`none`")
check_all("section-1-skips-on-none", block(skill, "## 1. Ask if this needs documenting", r"^## "),
          "`none`", "skip", "section 2")
check_all("headless-logs-none-skip", headless, "unattended: docs skipped — docsDestination none")
check_all("summary-says-no-docs", block(skill, "## 3. Close out", r"^## "), "no docs", "why")
check_all("links-contract", skill, "`../feature-recipe/references/headless.md`",
          "`../feature-recipe/references/recipe-card-template.md`")

broken = []
for target in sorted(set(re.findall(r"`(\.{1,2}/[^`\s]+\.md)`", skill))):
    if not (SKILL / target).resolve().exists():
        broken.append(target)
check("links-resolve", SKILL_MD.exists() and not broken, f"broken: {broken}")

check("old-phase-gone", not OLD.exists(), f"{OLD} still exists")

check("readme-section", re.search(r"^### code-docs$", readme, re.MULTILINE), "README has no ### code-docs")
check_all("readme-validate-command", block(readme, "## Validate a change", r"^## Falsify"), "check-code-docs.py")

width = max(len(name) for name, _, _ in results)
for name, ok, detail in results:
    line = f"{'PASS' if ok else 'FAIL'}  {name.ljust(width)}"
    if detail and not ok:
        line += f"  {detail}"
    print(line)

failed = [name for name, ok, _ in results if not ok]
print(f"\n{len(results) - len(failed)}/{len(results)} checks passed")
sys.exit(1 if failed else 0)
