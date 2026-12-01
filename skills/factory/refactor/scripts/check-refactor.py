#!/usr/bin/env python3
import json
import re
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
FACTORY = SKILL.parent
REPO = SKILL.parents[2]
SKILL_MD = SKILL / "SKILL.md"
STAGE = SKILL / "stage.json"
README = REPO / "README.md"
TEMPLATE = FACTORY / "feature-recipe" / "references" / "recipe-card-template.md"
PHASE0 = FACTORY / "feature-recipe" / "phases" / "phase-0-start.md"
FEATURE_RECIPE = FACTORY / "feature-recipe" / "SKILL.md"
CODE = FACTORY / "code" / "SKILL.md"
RELAY = FACTORY / "recipe-relay" / "SKILL.md"
SIGNALS = FACTORY / "assembly-line" / "references" / "signals.json"
BUILD_CATALOG = FACTORY / "assembly-line" / "scripts" / "build-catalog.py"
APPLY_SIGNALS = FACTORY / "assembly-line" / "scripts" / "apply-signals.py"
VALIDATE_LINE = FACTORY / "assembly-line" / "scripts" / "validate-line.py"
CATALOG = FACTORY / "assembly-line" / "references" / "catalog.json"
DSH_TEST = REPO / "dsh" / "index.test.mjs"
MARKETPLACE = REPO / ".claude-plugin" / "marketplace.json"
PLUGINS = [MARKETPLACE, REPO / ".codex-plugin" / "plugin.json"]
MANIFESTS = PLUGINS + [REPO / "package.json"]

PRIVATE = ["~/dev/", "aopost", "felipe", "linear-server", "goto-", "cw new", "controller", "ao-adr"]

SECTIONS = [
    "## Input",
    "## Output",
    "## 1. Find what changed",
    "## 2. Find the standards",
    "## 3. Refactor in small steps",
    "## 4. Run the checks",
    "## 5. Close the stage",
    "## 6. Stage done",
    "## Headless",
    "## Stage rules",
]

STAGE_JSON = {
    "spec": "../assembly-line/references/stage-spec.md",
    "takes": ["## Interfaces", "## TDD Test Mapping", "## Quality Gate Results"],
    "delivers": {
        "sections": ["## Refactor", "## Quality Gate Results", "## Decisions", "## Open Questions"],
        "fields": ["phase", "phasesCompleted", "lastTouched"],
        "verdicts": ["done", "blocked"],
    },
    "return": {"blocked": {"to": "refactor", "limit": 0, "past": "needs-input"}},
    "signals": [],
    "gate": "auto",
}

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))


def read(path):
    return path.read_text() if path.exists() else ""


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


def manifest_version(path):
    body = load(path)
    if "plugins" not in body:
        return body.get("version")
    versions = {entry.get("version") for entry in body["plugins"]}
    return versions.pop() if len(versions) == 1 else str(sorted(map(str, versions)))


skill = read(SKILL_MD)
readme = read(README)
template = read(TEMPLATE)
phase0 = read(PHASE0)
code = read(CODE)
relay = read(RELAY)

check("skill-exists", SKILL_MD.exists(), f"{SKILL_MD} missing")

frontmatter = re.match(r"^---\n(.*?)\n---\n", skill, re.DOTALL)
fields = dict(re.findall(r"^(\w+): (.+)$", frontmatter.group(1), re.MULTILINE)) if frontmatter else {}
check("frontmatter-name", fields.get("name") == "refactor", f"name is {fields.get('name')!r}")
check("frontmatter-description", len(fields.get("description", "")) > 40, "description missing or too short")

found = re.findall(r"^## .*$", skill, re.MULTILINE)
check("section-order", found == SECTIONS, f"headings are {found}")

check_all("finds-changes", block(skill, "## 1. Find what changed", r"^## "),
          "refactor-base:", "merge-base", "`## TDD Test Mapping`")
check_all("reads-standards", block(skill, "## 2. Find the standards", r"^## "),
          "`../../quality/code-standards/SKILL.md`")
check_all("keeps-behaviour", block(skill, "## 3. Refactor in small steps", r"^## "),
          "behaviour", "`## Interfaces`", "never touch a test", "never fixed by changing the test",
          "easier to read", "easier to understand", "clean", "green", "revert", "commit",
          "refactor(<scope>):", "`git commit -- <paths>`")
check_all("runs-checks", block(skill, "## 4. Run the checks", r"^## "),
          "scoped", "lint", "type-check", "deferred to ci", "no test file changed", "`prUrl`", "push")
check_all("closes-stage", block(skill, "## 5. Close the stage", r"^## "),
          "`## Refactor`", "`none — <reason>`", "`## Quality Gate Results`", "`## Decisions`",
          "`phase: 'refactor'`", "`phasesCompleted`", "`lastTouched`", "`done`", "`blocked`")
check_all("hands-on", block(skill, "## 6. Stage done", r"^## "),
          "New session (recommended)", "`../prepare-pr/SKILL.md`")
check_all("keeps-headless", block(skill, "## Headless", r"^## "),
          "`runNext: refactor`", "unattended:", "`../prepare-pr/SKILL.md`", "### Ending a run")
check_all("log-prefixes", skill, "`relay:`", "`line:`", "`unattended:`",
          "`../feature-recipe/references/recipe-card-template.md`",
          "`../feature-recipe/references/headless.md`")

broken = [target for target in sorted(set(re.findall(r"`(\.{1,2}/[^`\s]+\.md)`", skill)))
          if not (SKILL / target).resolve().exists()]
check("links-resolve", SKILL_MD.exists() and not broken, f"broken: {broken}")
check("no-skill-dir-var", SKILL_MD.exists() and "${CLAUDE_SKILL_DIR}" not in skill,
      "SKILL.md missing or names ${CLAUDE_SKILL_DIR}")
leaks = [word for word in PRIVATE if word in skill.lower()]
check("private-free", SKILL_MD.exists() and not leaks, f"private content: {leaks}")

check("stage-exact", load(STAGE) == STAGE_JSON, "stage.json differs from the expected shape")
check("catalog-has-refactor", load(CATALOG).get("stages", {}).get("refactor") is not None,
      "catalog.json has no refactor; run build-catalog.py")

rows = load(SIGNALS).get("signals", [])
security = [row for row in rows if row.get("signal") == "touches-security"]
check("security-after-refactor", security and all(row.get("where") == "after refactor" for row in security),
      f"touches-security rows: {security}")

for path in (BUILD_CATALOG, APPLY_SIGNALS, VALIDATE_LINE):
    kept = re.search(r"^KEPT = \((.*)\)$", read(path), re.MULTILINE)
    check(f"kept-{path.stem}", kept and '"refactor"' in kept.group(1), f"{path.name} KEPT lacks refactor")

check_all("code-hands-to-refactor", block(code, "## 12. Stage done", r"^## "), "`../refactor/SKILL.md`")
check_all("code-headless-to-refactor", block(code, "## Headless", r"^### "), "`../refactor/SKILL.md`")
check("code-no-longer-to-prepare-pr", "`../prepare-pr/SKILL.md`" not in block(code, "## 12. Stage done", r"^## "),
      "code's section 12 still loads prepare-pr")

check_all("phase0-routes-refactor", phase0, "`../../refactor/SKILL.md`", "A `runNext` of `refactor`")
table = block(phase0, "| Last completed phase | Next phase file |", r"\n\n")
code_row = next((line for line in table.splitlines() if line.startswith("| `tasting`, or `code`")), "")
refactor_row = next((line for line in table.splitlines() if line.startswith("| `refactor`")), "")
check("phase0-code-row", "`../../refactor/SKILL.md`" in code_row, f"code row: {code_row!r}")
check("phase0-refactor-row", "`../../prepare-pr/SKILL.md`" in refactor_row, f"refactor row: {refactor_row!r}")

check_all("feature-recipe-names-it", read(FEATURE_RECIPE), "`refactor` (`../refactor/SKILL.md`)")
check_all("relay-runs-it", relay, "../refactor/SKILL.md", "refactor unit")

headings = re.findall(r"^## .*$", template, re.MULTILINE)
after_qg = headings[headings.index("## Quality Gate Results") + 1] if "## Quality Gate Results" in headings[:-1] else None
check("template-section", after_qg == "## Refactor", f"heading after ## Quality Gate Results is {after_qg!r}")
check_all("template-phase-token", template, "`code`, `refactor`, `prepare-pr`")

check("readme-section", re.search(r"^### refactor$", readme, re.MULTILINE), "README has no ### refactor")
check_all("readme-intro", readme, "`refactor` cleans the code", "refactor/ SKILL.md + stage.json + scripts/")
check_all("readme-validate", block(readme, "## Validate a change", r"^## Falsify"),
          "skills/factory/refactor/scripts/check-refactor.py", "check-stage-spec.py skills/factory/refactor",
          "`check-refactor.py` is `refactor`'s own check")

check("dsh-lists-it", "'refactor'," in read(DSH_TEST), "dsh/index.test.mjs does not list refactor")
factory = next((p for p in load(MARKETPLACE).get("plugins", []) if p.get("name") == "factory"), {})
check("marketplace-lists-it", "./skills/factory/refactor" in factory.get("skills", []),
      "factory plugin skills lack ./skills/factory/refactor")

versions = {str(m.relative_to(REPO)): manifest_version(m) for m in MANIFESTS}
check("manifests-version", len(set(versions.values())) == 1 and None not in versions.values(),
      f"manifest versions differ: {versions}")


def minor_of(version):
    match = re.match(r"^(\d+)\.(\d+)\.\d+$", version or "")
    return (int(match.group(1)), int(match.group(2))) if match else (0, 0)


check("version-bumped", all(minor_of(v) > (3, 0) for v in versions.values()), f"version not past 3.0: {versions}")

width = max(len(name) for name, _, _ in results)
for name, ok, detail in results:
    line = f"{'PASS' if ok else 'FAIL'}  {name.ljust(width)}"
    if detail and not ok:
        line += f"  {detail}"
    print(line)

failed = [name for name, ok, _ in results if not ok]
print(f"\n{len(results) - len(failed)}/{len(results)} checks passed")
sys.exit(1 if failed else 0)
