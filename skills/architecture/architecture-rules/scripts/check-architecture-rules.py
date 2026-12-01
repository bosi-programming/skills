#!/usr/bin/env python3
import json
import re
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
REPO = SKILL.parents[2]
SKILL_MD = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else SKILL / "SKILL.md"
README = REPO / "README.md"
MARKETPLACE = REPO / ".claude-plugin" / "marketplace.json"
INDEX = SKILL.parent / "index.json"
REFERENCES = ["rules-template.md", "areas.md", "enforcement.md"]

PRIVATE = ["~/dev/", "aopost", "felipe", "clutch", "linear-server", "bosiarquitetura"]

SECTIONS = [
    "## Settings",
    "## What the person can ask",
    "## Ground rule",
    "## 1. Pick the target",
    "## 2. Read what is written",
    "## 3. Survey the code",
    "## 4. Decide, area by area",
    "## 5. Write the rules",
    "## 6. Plan the enforcement",
    "## 7. Point readers at the file",
    "## 8. Check and report",
]

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))


def read(path):
    return path.read_text(encoding="utf-8") if path.exists() else ""


def flatten(text):
    return " ".join(text.split()).lower()


def block(text, start):
    begin = text.find(start)
    if begin < 0:
        return ""
    rest = text[begin + len(start):]
    stop = re.search(r"^## ", rest, re.MULTILINE)
    return rest[:stop.start()] if stop else rest


def check_all(name, text, *phrases):
    lowered = flatten(text)
    missing = [phrase for phrase in phrases if phrase.lower() not in lowered]
    check(name, text and not missing, f"missing: {missing}" if missing else "section empty")


skill = read(SKILL_MD)
readme = read(README)

check("skill-exists", SKILL_MD.exists(), f"{SKILL_MD} missing")

frontmatter = re.match(r"^---\n(.*?)\n---\n", skill, re.DOTALL)
fields = dict(re.findall(r"^(\w+): (.+)$", frontmatter.group(1), re.MULTILINE)) if frontmatter else {}
check("frontmatter-name", fields.get("name") == "architecture-rules", f"name is {fields.get('name')!r}")
check("frontmatter-description", len(fields.get("description", "")) > 40, "description missing or too short")

found = re.findall(r"^## .*$", skill, re.MULTILINE)
check("section-order", found == SECTIONS, f"headings are {found}")

check_all("settings", block(skill, "## Settings"),
          "`architecture-rules.rulesFile`", "`ARCHITECTURE.md`", "`../../foundations/setup/references/config.md`")

check_all("ground-rule", block(skill, "## Ground rule"),
          "an observation is not a rule", "never writes a rule the person did not confirm",
          "`../../foundations/epistemic-action/SKILL.md`")

check_all("target", block(skill, "## 1. Pick the target"),
          "monorepo", "whole repository", "narrow", "never contradict")

check_all("read-written", block(skill, "## 2. Read what is written"),
          "adr", "`AGENTS.md`", "update mode")

check_all("survey", block(skill, "## 3. Survey the code"),
          "$SKILL_DIR/scripts/import-graph.py", "--depth", "--alias", "cycles", "`./references/areas.md`")

check_all("decide", block(skill, "## 4. Decide, area by area"),
          "numbered list", "recommend", "what the code does today", "no rule")

check_all("write", block(skill, "## 5. Write the rules"),
          "`./references/rules-template.md`", "never renumber", "retired", "`last-reviewed`")

check_all("enforce", block(skill, "## 6. Plan the enforcement"),
          "`./references/enforcement.md`", "already", "approves", "`review`", "better-code-review")

check_all("point", block(skill, "## 7. Point readers at the file"), "`AGENTS.md`", "approves")

check_all("report", block(skill, "## 8. Check and report"), "- [ ]", "open questions")

broken = []
for target in sorted(set(re.findall(r"`(\.{1,2}/[^`\s]+\.(?:md|py))`", skill))):
    if not (SKILL / target).resolve().exists():
        broken.append(target)
check("links-resolve", SKILL_MD.exists() and not broken, f"broken: {broken}")

check("script-exists", (SKILL / "scripts" / "import-graph.py").exists(), "scripts/import-graph.py missing")
missing_refs = [name for name in REFERENCES if not (SKILL / "references" / name).exists()]
check("references-exist", not missing_refs, f"missing: {missing_refs}")

check("no-skill-dir-var", SKILL_MD.exists() and "${CLAUDE_SKILL_DIR}" not in skill,
      "SKILL.md missing or names ${CLAUDE_SKILL_DIR}")

bundle = skill + "".join(read(SKILL / "references" / name) for name in REFERENCES)
leaks = [word for word in PRIVATE if word in bundle.lower()]
check("private-free", SKILL_MD.exists() and not leaks, f"private content: {leaks}")

marketplace = json.loads(read(MARKETPLACE) or "{}")
architecture = next((p for p in marketplace.get("plugins", []) if p.get("name") == "architecture"), {})
check("marketplace-lists-skill", "./skills/architecture/architecture-rules" in architecture.get("skills", []),
      "architecture plugin does not list the skill")

index = json.loads(read(INDEX) or "{}")
check("index-lists-skill", any(s.get("name") == "architecture-rules" for s in index.get("skills", [])),
      "skills/architecture/index.json does not list the skill")

check("readme-section", re.search(r"^### architecture-rules$", readme, re.MULTILINE), "README has no ### architecture-rules")
validate = re.search(r"^## Validate a change\n(.*?)(?=^## |\Z)", readme, re.S | re.M)
validate_text = validate.group(1) if validate else ""
check_all("readme-validate-command", validate_text,
          "python3 skills/architecture/architecture-rules/scripts/check-architecture-rules.py",
          "python3 skills/architecture/architecture-rules/scripts/test_import_graph.py")

width = max(len(name) for name, _, _ in results)
for name, ok, detail in results:
    line = f"{'PASS' if ok else 'FAIL'}  {name.ljust(width)}"
    if detail and not ok:
        line += f"  {detail}"
    print(line)

failed = [name for name, ok, _ in results if not ok]
print(f"\n{len(results) - len(failed)}/{len(results)} checks passed")
sys.exit(1 if failed else 0)
