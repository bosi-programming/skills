import re
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
REPO = SKILL.parents[2]
SKILL_MD = SKILL / "SKILL.md"
README = REPO / "README.md"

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
checking = block(skill, "## Checking code against it", r"^## ")

check_all("tooling-config-read", checking, "type-check")
check_all("no-config-skips-nothing", checking)
check("no-bare-tooling-skip", "skip anything a formatter, linter, or type-checker enforces" not in flatten(checking), "still says skip anything a formatter, linter, or type-checker enforces")

context = SKILL / "references" / "repo-context.md"
check_all("shared-discovery", read(context), "repo_context.py", "--remember", "`Repo context: <dir>`")
check("context-script", (SKILL / "scripts" / "repo_context.py").is_file(), "missing context script")
for driver in ("assembly-line", "recipe-relay"):
    check_all(f"context-{driver}", read(REPO / "skills" / "factory" / driver / "SKILL.md"),
              "`Repo context: <absolute dir>`", "../../quality/code-standards/scripts/repo_context.py")
for consumer in ("factory/plan-code", "factory/test", "factory/code", "factory/refactor",
                 "quality/review-fix", "quality/better-code-review"):
    check_all(f"context-{consumer}", read(REPO / "skills" / consumer / "SKILL.md"), "`Repo context:`")

catalog = re.findall(r"^- `([^`]+\.md)`", skill, re.MULTILINE)
unresolved = [path for path in catalog if not (SKILL / path).exists()]
check("catalog-resolves", catalog and not unresolved, f"unresolved: {unresolved}")

check_all("readme-validate-command", block(readme, "## Validate a change", r"^## "), "check-tooling-rule.py")

width = max(len(name) for name, _, _ in results)
for name, ok, detail in results:
    line = f"{'PASS' if ok else 'FAIL'}  {name.ljust(width)}"
    if detail and not ok:
        line += f"  {detail}"
    print(line)

failed = [name for name, ok, _ in results if not ok]
print(f"\n{len(results) - len(failed)}/{len(results)} checks passed")
sys.exit(1 if failed else 0)
