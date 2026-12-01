#!/usr/bin/env python3
import re
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
REPO = SKILL.parents[2]
SKILL_MD = SKILL / "SKILL.md"
README = REPO / "README.md"
CONFIG_MD = REPO / "skills" / "foundations" / "setup" / "references" / "config.md"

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
units = block(skill, "## 2. Run one unit per sub-agent", r"^## ")
learnings = block(skill, "## 7. Learnings", r"^## ")

check_all("stage-rules", units, "`.bosi-skills/<stage>.md`", "`Stage rules:`", "after `Project rules:`", "each phase file", "No body means no stage rules")
check_all("stage-rules-review-fix", block(skill, "## 5. Review and fix", r"^## "), "`.bosi-skills/review-fix.md`")
check_all("answer-logged", block(skill, "## 1. Start or resume", r"^## "), "`relay: answer <id>: <answer>`", "word for word")
check_all("writes-learnings", learnings, "`## Learnings`", "`../../foundations/setup/references/config.md`", "## Writing a learning",
          "`blocked`", "`needs-input`", "`relay: answer`", "`review-fix`", "report")
check_all("learnings-checked-mark", learnings, "`relay: learnings checked`", "after the last", "even when it writes nothing")
check_all("stop-reports-after-learnings", block(skill, "## 4. Stop conditions", r"^## "), "section 6 and section 7")
check_all("config-checked-mark", read(CONFIG_MD), "learnings checked", "`Stage rules:`")
check("readme-validate-command", "skills/factory/recipe-relay/scripts/check-learnings.py" in block(read(README), "## Validate a change", r"^## "),
      "README must list check-learnings.py")

width = max(len(name) for name, _, _ in results)
for name, ok, detail in results:
    line = f"{'PASS' if ok else 'FAIL'}  {name.ljust(width)}"
    if detail and not ok:
        line += f"  {detail}"
    print(line)

failed = [name for name, ok, _ in results if not ok]
print(f"\n{len(results) - len(failed)}/{len(results)} checks passed")
sys.exit(1 if failed else 0)
