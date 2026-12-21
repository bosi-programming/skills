import re
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
REPO = SKILL.parents[2]
SKILL_MD = SKILL / "SKILL.md"
README = REPO / "README.md"
UI_REVIEW = REPO / "skills" / "quality" / "ui-review" / "SKILL.md"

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
check_all("ui-reference", block(skill, "### UI review", r"^##"), "`./references/ui-review.md`")
ui = read(SKILL / "references" / "ui-review.md")
work = read(UI_REVIEW)

check("ui-section-exists", ui, "recipe-relay must have a `### UI review` section")
check_all("only-ui-changes", ui, "a person sees", "skip")
check_all("runs-after-tasting", ui, "after the fix and taste agent returns")
polling = [word for word in ("polls", "screenshots.done", "at the same time") if word in flatten(ui)]
check("no-polling", not polling, f"reviewer still waits on a signal: {polling}")
check_all("reviewer-takes-no-screenshots", work,"never starts the app", "takes no screenshots")
check_all("stale-screenshots", ui, "clears the folder")
check_all("no-screenshots-signal", ui, "`none: <reason>`", "no reviewer starts")
check_all("design-source", work, "the design", "never guess")
check_all("inconclusive", ui + work, "inconclusive")
check_all("severity", work, "critical", "major", "minor")
check_all("blocking-routes", ui, "back to the fix agent", "twice")
check_all("cap-stops", ui, "`runstatus: needs-input`")
check_all("minor-logged", work, "`## quality gate results`")
check_all("card-section", work, "`## ui review`")
check_all("relay-prefix", ui, "`relay:`")
check("unit-list-names-ui", "_ui review_" in flatten(block(skill, "## 2.", r"^### ")),
      "section 2 must name the UI review unit")
check_all("ui-loads-skill", ui, "`../../../quality/ui-review/skill.md`")
check("ui-text-moved", "walk the design" not in flatten(ui), "relay still holds the comparison step")

check_all("readme-validate-command", block(readme, "## Validate a change", r"^## "), "check-ui-review.py")

unresolved = [path for path in re.findall(r"`(\.\.?/[^`]+\.md)`", skill) if not (SKILL / path).resolve().exists()]
check("links-resolve", not unresolved, f"unresolved: {unresolved}")

width = max(len(name) for name, _, _ in results)
for name, ok, detail in results:
    line = f"{'PASS' if ok else 'FAIL'}  {name.ljust(width)}"
    if detail and not ok:
        line += f"  {detail}"
    print(line)

failed = [name for name, ok, _ in results if not ok]
print(f"\n{len(results) - len(failed)}/{len(results)} checks passed")
sys.exit(1 if failed else 0)
