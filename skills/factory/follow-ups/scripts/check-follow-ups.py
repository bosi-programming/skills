#!/usr/bin/env python3
import json
import re
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
REPO = SKILL.parents[2]
SKILL_MD = SKILL / "SKILL.md"
STAGE = SKILL / "stage.json"
README = REPO / "README.md"
TEMPLATE = REPO / "skills" / "factory" / "feature-recipe" / "references" / "recipe-card-template.md"
PLUGINS = [REPO / ".claude-plugin" / "marketplace.json", REPO / ".codex-plugin" / "plugin.json"]
MANIFESTS = PLUGINS + [REPO / "package.json"]

PRIVATE = ["~/dev/", "aopost", "felipe", "linear-server", "goto-", "cw new", "controller", "ao-adr"]

SECTIONS = [
    "## Input",
    "## Output",
    "## 1. Read the open items",
    "## 2. Fix in the PR",
    "## 3. Write the follow-ups",
    "## Headless",
    "## Stage rules",
]

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))


def read(path):
    return path.read_text() if path.exists() else ""


def manifest_version(path):
    body = json.loads(read(path))
    if "plugins" not in body:
        return body.get("version")
    versions = {entry.get("version") for entry in body["plugins"]}
    return versions.pop() if len(versions) == 1 else str(sorted(map(str, versions)))


def load(path):
    try:
        return json.loads(read(path) or "{}")
    except ValueError:
        return {}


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
    check(name, text and not missing, f"missing: {missing}" if missing else "block missing")


skill = read(SKILL_MD)
readme = read(README)
template = read(TEMPLATE)
stage = load(STAGE)

check("skill-exists", SKILL_MD.exists(), f"{SKILL_MD} missing")

frontmatter = re.match(r"^---\n(.*?)\n---\n", skill, re.DOTALL)
fields = dict(re.findall(r"^(\w+): (.+)$", frontmatter.group(1), re.MULTILINE)) if frontmatter else {}
check("frontmatter-name", fields.get("name") == "follow-ups", f"name is {fields.get('name')!r}")
check("frontmatter-description", len(fields.get("description", "")) > 40, "description missing or too short")

found = re.findall(r"^## .*$", skill, re.MULTILINE)
check("section-order", found == SECTIONS, f"headings are {found}")

check_all(
    "reads-items",
    block(skill, "## 1. Read the open items", r"^## "),
    "`## Open Questions`",
    "`answer:`",
    "`## Quality Gate Results`",
    "`Not verified:`",
    "`medium`",
    "`low`",
    "`moderate`",
    "`minor`",
    "`none`",
    "`## Decisions`",
    "`unattended:`",
    "skip lines that start `unattended: follow-ups`",
)

check_all(
    "fixes-in-pr",
    block(skill, "## 2. Fix in the PR", r"^## "),
    "`prUrl`",
    "`quality-gate`",
    "`open-question`",
    "already lists as `fixed`",
)

check_all(
    "writes-follow-ups",
    block(skill, "## 3. Write the follow-ups", r"^## "),
    "`## Follow-ups`",
    "`- <kind> <ref> — fixed — <commit>`",
    "`- <kind> <ref> — ignored — <why not fixed>`",
    "`- none — no open items on the card`",
    "`<prefix> follow-ups — <f> fixed, <n> ignored`",
    "`done`",
    "`lastTouched`",
)

ticket_words = [word for word in ["Source: <run ticket>", "follow-up: what the", "related to the run ticket",
                                  "tracker tool", "opened | updated | matched"] if word.lower() in skill.lower()]
check("no-ticket-steps", SKILL_MD.exists() and not ticket_words, f"still names ticket steps: {ticket_words}")

check_all("keeps-headless", block(skill, "## Headless", r"^## "),
          "unattended:", "`runStatus: blocked`")
check_all("log-prefixes", skill, "`relay:`", "`line:`", "`unattended:`", "`follow-ups:`",
          "`../feature-recipe/references/recipe-card-template.md`")

broken = []
for target in sorted(set(re.findall(r"`(\.{1,2}/[^`\s]+\.md)`", skill))):
    if not (SKILL / target).resolve().exists():
        broken.append(target)
check("links-resolve", SKILL_MD.exists() and not broken, f"broken: {broken}")
check("no-skill-dir-var", SKILL_MD.exists() and "${CLAUDE_SKILL_DIR}" not in skill,
      "SKILL.md missing or names ${CLAUDE_SKILL_DIR}")

leaks = [word for word in PRIVATE if word in skill.lower()]
check("private-free", SKILL_MD.exists() and not leaks, f"private content: {leaks}")

check("stage-exact",
      stage == {
          "spec": "../assembly-line/references/stage-spec.md",
          "takes": ["task", "prUrl", "## Open Questions", "## Quality Gate Results", "## Decisions"],
          "delivers": {
              "sections": ["## Follow-ups", "## Decisions"],
              "fields": ["lastTouched"],
              "verdicts": ["done", "blocked"],
          },
          "return": {"blocked": {"to": "follow-ups", "limit": 0, "past": "needs-input"}},
          "signals": [],
          "gate": "auto",
      },
      "stage.json differs from the card's Interfaces")

template_block = block(template, "\n## Follow-ups\n", r"^## ")
check("template-section",
      re.search(r"^## Follow-ups$", template, re.MULTILINE) and "follow-ups" in template_block.lower(),
      "card template has no ## Follow-ups section written by follow-ups")
check_all("template-formats", template_block, "<commit>")
check("template-ignored-format", "<ref> — ignored — <why not fixed>" in template_block,
      "card template lacks the ignored line format")
template_comment = template_block.split("-->")[0]
check("template-no-ticket", "ticket" not in template_comment.lower(), "card template still names a ticket")
headings = re.findall(r"^## .*$", template, re.MULTILINE)
after_pr = headings[headings.index("## PR") + 1] if "## PR" in headings[:-1] else None
check("template-after-pr", after_pr == "## Follow-ups", f"heading after ## PR is {after_pr!r}")

check("readme-section", re.search(r"^### follow-ups$", readme, re.MULTILINE), "README has no ### follow-ups")
check_all("readme-intro", readme, "`follow-ups` fixes what a run left open in the same PR and ignores the rest",
          "follow-ups/ SKILL.md + stage.json + scripts/")
check_all("readme-validate-paragraph", block(readme, "## Validate a change", r"^## Falsify"),
          "`check-follow-ups.py` is `follow-ups`' own check")
check_all("readme-validate-command", block(readme, "## Validate a change", r"^## Falsify"),
          "skills/factory/follow-ups/scripts/check-follow-ups.py", "check-stage-spec.py skills/factory/follow-ups")

missing_name = [str(m.relative_to(REPO)) for m in PLUGINS
                if "follow-ups step" not in (text := " ".join(str(entry.get("description", ""))
                                                     for entry in [load(m), *load(m).get("plugins", [])]).lower())
                or "follow-up ticket" in text]
check("manifests-name-it", not missing_name, f"description lacks the follow-ups step or names a ticket: {missing_name}")

manifest_versions = {str(m.relative_to(REPO)): manifest_version(m) for m in MANIFESTS}
check("manifests-version", len(set(manifest_versions.values())) == 1 and None not in manifest_versions.values(),
      f"manifest versions differ: {manifest_versions}")


def minor_of(version):
    match = re.match(r"^(\d+)\.(\d+)\.\d+$", version or "")
    return (int(match.group(1)), int(match.group(2))) if match else (0, 0)


check("version-bumped", all(minor_of(v) > (5, 32) for v in manifest_versions.values()),
      f"version not past 5.32: {manifest_versions}")

width = max(len(name) for name, _, _ in results)
for name, ok, detail in results:
    line = f"{'PASS' if ok else 'FAIL'}  {name.ljust(width)}"
    if detail and not ok:
        line += f"  {detail}"
    print(line)

failed = [name for name, ok, _ in results if not ok]
print(f"\n{len(results) - len(failed)}/{len(results)} checks passed")
sys.exit(1 if failed else 0)
