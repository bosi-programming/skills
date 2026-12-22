import json
import re
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
SKILLS = SKILL.parents[1]
REPO = SKILLS.parent
SKILL_MD = SKILL / "SKILL.md"
CONFIG_MD = SKILL / "references" / "config.md"
TEMPLATE_DIR = SKILL / "assets" / "bosi-skills"
SPLIT = SKILL / "scripts" / "split-config.py"
WORK_SUMMARY = SKILLS / "journal" / "work-summary"
WEEK_SUMMARY = SKILLS / "journal" / "week-summary"
SHIP_PR = SKILLS / "factory" / "ship-pr"
README = REPO / "README.md"
AGENTS = REPO / "AGENTS.md"

KEYS = {
    "work-summary.outputDir": "~/work-sessions",
    "week-summary.reviewsDir": "~/week-reviews",
    "week-summary.weekStart": "saturday",
    "week-summary.proseSkill": "un-ai",
    "week-summary.logicSymbols": "true",
    "week-summary.valuesHeading": "Values",
    "week-summary.bragFile": "''",
    "feature-recipe.cardsDir": "./recipes",
    "feature-recipe.defaultMode": "regular",
    "better-code-review.defaultMode": "conversation",
    "better-code-review.reviewerModel": "''",
    "better-code-review.reviewMode": "fast",
    "recipe-relay.codingModel": "''",
    "recipe-relay.startState": "In Progress",
    "recipe-relay.reviewState": "In Review",
    "recipe-relay.doneState": "Done",
    "recipe-relay.uiReviewerModel": "''",
    "a11y-check.devCommand": "''",
    "a11y-check.baseUrl": "''",
    "recipe-relay.routineModel": "''",
    "assembly-line.codingModel": "''",
    "assembly-line.routineModel": "''",
    "assembly-line.uiReviewerModel": "''",
    "assembly-line.defaultModel": "''",
    "assembly-line.startState": "In Progress",
    "assembly-line.reviewState": "In Review",
    "assembly-line.doneState": "Done",
    "assembly-line.runLog": "~/.bosi-skills/runs.jsonl",
"assembly-line.lineFile": "{cardsDir}/{ticket}.line.json",
"assembly-line.lineDestination": "ticket",
    "assembly-line.delivery": "pr",
    "plan-assembly-line.autoApprove": "false",
    "feature-recipe.runWorkSummary": "true",
    "feature-recipe.docsDestination": "''",
    "ship-pr.titleFormat": "type(scope): subject [KEY]",
    "ship-pr.approvalGate": "true",
    "ship-pr.draft": "false",
    "ship-pr.validateCommands": "[]",
    "ship-pr.trackerServer": "''",
    "uml.outputDir": "docs/uml",
    "uml.plantumlJar": "''",
    "uml.plantumlServer": "local",
    "uml.idleMinutes": "30",
    "non-functional-requirements.docsDir": "docs/projects",
    "architecture-rules.rulesFile": "ARCHITECTURE.md",
    "open-restaurant.repoByLabel": "{}",
    "open-restaurant.implementedState": "In Review",
    "open-restaurant.doneState": "Done",
    "open-restaurant.envName": "{parent}",
    "open-restaurant.reviewChannel": "''",
    "open-restaurant.judgeModel": "''",
    "open-restaurant.qaModel": "''",
    "open-restaurant.fixModel": "''",
    "open-restaurant.autoGates": "false",
    "pause-work.destination": "''",
    "pause-work.project": "''",
    "pause-work.due": "tomorrow",
    "pause-work.labels": "[]",
    "weekly-planning.destination": "''",
    "weekly-planning.source": "''",
    "weekly-planning.workHours": "09:00-18:00",
    "weekly-planning.hoursPerPoint": "4",
    "weekly-planning.maxTickets": "2",
    "plan-work.standard": "''",
    "plan-work.lint": "''",
    "plan-work.team": "''",
    "plan-work.labels": "{}",
    "plan-work.repos": "[]",
    "plan-work.featureFlags": "false",
    "plan-work.flagEngine": "''",
    "plan-work.design": "required",
    "plan-work.defaultMeasure": "''",
    "plan-work.role": "''",
}

DERIVED = [
    "week-summary.workSessionsDir",
    "week-summary.githubLogin",
    "week-summary.email",
    "week-summary.sessionCitation",
]

CONSUMERS = {
    SKILLS / "journal" / "work-summary" / "SKILL.md": ["work-summary.outputDir"],
    SKILLS / "journal" / "week-summary" / "SKILL.md": [key for key in KEYS if key.startswith("week-summary.")] + DERIVED,
    SKILLS / "factory" / "feature-recipe" / "phases" / "phase-0-start.md": [
        "feature-recipe.cardsDir",
        "feature-recipe.defaultMode",
    ],
    SKILLS / "quality" / "better-code-review" / "SKILL.md": [key for key in KEYS if key.startswith("better-code-review.")],
    SKILLS / "factory" / "recipe-relay" / "SKILL.md": ["recipe-relay.codingModel", "recipe-relay.routineModel", "recipe-relay.startState", "recipe-relay.reviewState", "recipe-relay.doneState"],
    SKILLS / "factory" / "assembly-line" / "SKILL.md": [key for key in KEYS if key.startswith("assembly-line.")] + ["feature-recipe.cardsDir"],
    SKILLS / "factory" / "assembly-line-lite" / "SKILL.md": [
        "feature-recipe.cardsDir", "assembly-line.lineFile", "assembly-line.delivery",
        "assembly-line.startState", "assembly-line.reviewState", "assembly-line.doneState",
    ],
    SKILLS / "planning" / "plan-assembly-line" / "SKILL.md": ["assembly-line.runLog", "assembly-line.lineFile", "assembly-line.lineDestination", "plan-assembly-line.autoApprove"],
    SKILLS / "quality" / "review-fix" / "SKILL.md": ["recipe-relay.codingModel", "recipe-relay.routineModel"],
    SKILLS / "quality" / "ui-review" / "SKILL.md": ["recipe-relay.uiReviewerModel"],
    SKILLS / "quality" / "a11y-check" / "SKILL.md": ["a11y-check.devCommand", "a11y-check.baseUrl"],
    SKILLS / "factory" / "code-docs" / "SKILL.md": [
        "feature-recipe.runWorkSummary",
        "feature-recipe.docsDestination",
    ],
    SKILLS / "factory" / "ship-pr" / "SKILL.md": [key for key in KEYS if key.startswith("ship-pr.")],
    SKILLS / "architecture" / "uml" / "SKILL.md": [key for key in KEYS if key.startswith("uml.")],
    SKILLS / "architecture" / "non-functional-requirements" / "SKILL.md": ["non-functional-requirements.docsDir"],
    SKILLS / "architecture" / "architecture-rules" / "SKILL.md": ["architecture-rules.rulesFile"],
    SKILLS / "factory" / "open-restaurant" / "SKILL.md": [key for key in KEYS if key.startswith("open-restaurant.")] + ["assembly-line.startState"],
    SKILLS / "factory" / "judge" / "SKILL.md": ["open-restaurant.judgeModel"],
    SKILLS / "factory" / "contract" / "SKILL.md": ["open-restaurant.judgeModel"],
    SKILLS / "factory" / "merge" / "SKILL.md": ["open-restaurant.doneState"],
    SKILLS / "factory" / "qa" / "SKILL.md": ["open-restaurant.envName", "open-restaurant.qaModel", "open-restaurant.fixModel"],
    SKILLS / "factory" / "review-request" / "SKILL.md": ["open-restaurant.reviewChannel"],
    SKILLS / "journal" / "pause-work" / "SKILL.md": [key for key in KEYS if key.startswith("pause-work.")],
    SKILLS / "planning" / "weekly-planning" / "SKILL.md": [key for key in KEYS if key.startswith("weekly-planning.")],
    SKILLS / "planning" / "plan-work" / "SKILL.md": [key for key in KEYS if key.startswith("plan-work.")] + ["assembly-line.lineDestination", "assembly-line.lineFile"],
}

SECTIONS = {
    "recipe-relay": SKILLS / "factory" / "recipe-relay" / "SKILL.md",
    "better-code-review": SKILLS / "quality" / "better-code-review" / "SKILL.md",
    "plan-work": SKILLS / "planning" / "plan-work" / "SKILL.md",
}

PRIVATE = ["~/dev/", "notion.com", "check-kinds", "llm-work-session", "dao-", "core values", "2-areas/", "lattice", "felipe", "always-do-right", "refipipeline", "linear-server", "aopost"]

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))


def read(path):
    return path.read_text() if path.exists() else ""


def flatten(text):
    return " ".join(text.split()).lower()


def frontmatter(text):
    match = re.match(r"---\n(.*?)\n---\n", text, re.DOTALL)
    return match.group(1) if match else ""


def links_from(path, text):
    return [(path.parent / target).resolve() for target in re.findall(r"`(\.\.?/[^`\s]+\.md)`", text)]


skill = read(SKILL_MD)
config = read(CONFIG_MD)
templates = {path.stem: read(path) for path in sorted(TEMPLATE_DIR.glob("*.md"))}
template = "".join(templates.values())
GROUPS = sorted({key.split(".")[0] for key in KEYS})

check("setup-skill-exists", re.search(r"^name: setup$", skill, re.MULTILINE), "skills/foundations/setup/SKILL.md must declare name: setup")
check("setup-points-at-contract", "`./references/config.md`" in skill and "`./assets/bosi-skills/`" in skill,
      "setup must name ./references/config.md and ./assets/bosi-skills/")

flat = flatten(config)
check("config-names-folder", "`.bosi-skills/<group>.md`" in config, "config.md must name .bosi-skills/<group>.md")
check("config-lookup-order", re.search(r"current folder.*\$home.*default", flat), "config.md must give the order: current folder, $HOME, default")
check("config-per-key", "each setting" in flat, "config.md must say each setting falls back on its own")
missing = [key for key, default in KEYS.items() if f"`{key}`" not in config or f"`{default}`" not in config]
check("config-documents-keys", not missing, f"undocumented key or default: {missing}")

NONE_DETAIL = "{} must name `none` for feature-recipe.docsDestination"
config_row = next((line for line in config.splitlines() if line.lstrip().startswith("| `feature-recipe.docsDestination`")), "")
check("docs-destination-none:config", "`none`" in config_row, NONE_DETAIL.format("config.md"))
setup_step = next((line for line in skill.splitlines() if re.match(r"^\s*c\. Where feature docs go", line)), "")
check("docs-destination-none:setup", "`none`" in setup_step, NONE_DETAIL.format("setup SKILL.md"))

check("template-one-file-per-group", sorted(templates) == GROUPS, f"assets/bosi-skills/ holds {sorted(templates)}, groups are {GROUPS}")
for group in GROUPS:
    text = templates.get(group, "")
    flat = set(re.findall(r"^([A-Za-z]+):", frontmatter(text), re.MULTILINE))
    missing = [key for key in KEYS if key.startswith(f"{group}.") and key.split(".", 1)[1] not in flat]
    check(f"template-keys:{group}", text and not missing, f"assets/bosi-skills/{group}.md lacks {missing}")
    check(f"template-body:{group}", text.endswith("\n## Guidance\n\n## Learnings\n"), f"assets/bosi-skills/{group}.md must end with empty ## Guidance and ## Learnings")
check("template-is-private-free", not [w for w in PRIVATE if w in template.lower()], "template names private content")

for path, needed in CONSUMERS.items():
    text = read(path)
    name = path.relative_to(SKILLS).as_posix()
    points = CONFIG_MD.resolve() in links_from(path, text)
    absent = [key for key in needed if f"`{key}`" not in text]
    check(f"reads-config:{name}", points and not absent,
          f"needs a relative link to setup/references/config.md and keys {absent}" if not points or absent else "")

for name, path in SECTIONS.items():
    heading = f"## {name}"
    guide = f"`.bosi-skills/{name}.md`"
    check(f"guidance-documented:{name}", guide in config, f"config.md must name {guide}")
    check(f"guidance-asked:{name}", f"`{name}.md`" in skill, f"setup must ask for the guidance in `{name}.md`")
    check(f"guidance-read:{name}", guide in read(path), f"{path.relative_to(SKILLS).as_posix()} must read {guide}")

WHOLE_READ = re.compile(r"Read\s+`(?:\.\./)+foundations/setup/references/config\.md`")
for path in sorted(SKILLS.glob("*/*/SKILL.md")) + [SKILLS / "factory" / "feature-recipe" / "phases" / "phase-0-start.md"]:
    if path == SKILL_MD:
        continue
    check(f"no-whole-config-read:{path.parent.name}/{path.name}", path.exists() and not WHOLE_READ.search(read(path)),
          "the skill lists its keys, so it must not open config.md")
KEYS_AS = re.compile(r"keys? (?:below )?as\s+`(?:\.\./)+foundations/setup/references/config\.md`[^\n]*(?:\n(?!\n)[^\n]*)*")
for path in sorted(SKILLS.glob("*/*/SKILL.md")):
    paragraphs = [m.group(0) for m in KEYS_AS.finditer(read(path))]
    check(f"inline-settings-read:{path.parent.name}", all("cat .bosi-skills/" in p for p in paragraphs),
          "the sentence that links config.md must give the cat command, or the run opens config.md")
check("config-says-read-by-group", "cat .bosi-skills/<group>.md ~/.bosi-skills/<group>.md 2>/dev/null" in config, "config.md must give the lookup that reads one group's file")
check("config-learnings-rule", all(phrase in config for phrase in ["`## Guidance`", "`## Learnings`", "## Writing a learning"]),
      "config.md must name ## Guidance and ## Learnings and give the rule for writing a learning")
check("assembly-line-writes-learnings", "`## Learnings`" in read(SKILLS / "factory" / "assembly-line" / "SKILL.md"),
      "assembly-line must write learnings to ## Learnings")
CATALOG = SKILLS / "factory" / "assembly-line" / "references" / "catalog.json"
for stage in sorted(json.loads(read(CATALOG) or "{}").get("stages", {})):
    found = sorted(SKILLS.glob(f"*/{stage}/SKILL.md"))
    text = read(found[0]) if found else ""
    rules = text[text.find("\n## Stage rules\n"):] if "\n## Stage rules\n" in text else ""
    check(f"stage-reads-own-rules:{stage}",
          all(phrase in " ".join(rules.split()) for phrase in [f"`cat .bosi-skills/{stage}.md ~/.bosi-skills/{stage}.md 2>/dev/null`", "`Stage rules:`", "`## Learnings`", "`../../foundations/setup/references/config.md`"]),
          f"{stage} SKILL.md needs a ## Stage rules section that reads .bosi-skills/{stage}.md on its own")
    section = rules.split("\n## ", 2)[1] if rules.count("\n## ") >= 1 and rules else ""
    check(f"stage-rules-short:{stage}", rules and len(section.split()) <= 75,
          f"{stage} ## Stage rules must stay under 75 words, it has {len(section.split())}")
check("split-script-ships", SPLIT.exists() and "`$SKILL_DIR/scripts/split-config.py`" in skill, "setup must run $SKILL_DIR/scripts/split-config.py")
LEGACY_OK = {SKILL_MD, CONFIG_MD, SPLIT, SKILL / "scripts" / "test_split_config.py", SKILL / "scripts" / "check-config.py",
             SKILL / "evals" / "scenario-02.json"}
legacy = sorted(path.relative_to(REPO).as_posix() for path in [*SKILLS.rglob("*.md"), *SKILLS.rglob("*.py"), *SKILLS.rglob("*.json"), AGENTS]
                if path not in LEGACY_OK and re.search(r"bosi-skills\.md", read(path)))
check("no-single-file-left", not legacy, f"still name .bosi-skills.md: {legacy}")

missing = [key for key in DERIVED if f"`{key}`" not in config]
check("config-documents-derived-keys", not missing, f"undocumented key: {missing}")


def check_moved_skill(directory, extra=()):
    name = directory.name
    text = read(directory / "SKILL.md")
    check(f"{name}-exists", re.search(rf"^name: {name}$", text, re.MULTILINE), f"skills/{name}/SKILL.md missing")
    evals = sorted((directory / "evals").glob("scenario-*.json"))
    bodies = []
    for path in evals:
        try:
            json.loads(path.read_text())
            bodies.append(path.read_text())
        except ValueError:
            check(f"eval-parses:{name}/{path.name}", False, "not valid JSON")
    check(f"{name}-evals", evals, f"{name}/evals has no scenarios")
    shipped = text + "".join(bodies) + "".join(read(directory / path) for path in extra)
    leaks = [word for word in PRIVATE if word in shipped.lower()]
    check(f"{name}-is-private-free", not leaks, f"private content: {leaks}")
    return text


ws = check_moved_skill(WORK_SUMMARY)
check("work-summary-no-fixed-dir", "work-sessions" not in ws.replace("`~/work-sessions`", ""),
      "work-summary must take its folder from the config, not hard-code it")

wk = check_moved_skill(WEEK_SUMMARY, ["templates/week-review.md"])
check("week-summary-template", "`./templates/week-review.md`" in wk and (WEEK_SUMMARY / "templates" / "week-review.md").exists(),
      "week-summary must point at ./templates/week-review.md and ship it")
check("week-summary-no-fixed-dir", not re.search(r"~/\S*reviews", wk.replace("`~/week-reviews`", "")) and "bosi-programming" not in wk,
      "week-summary must take its folders and login from the config")

sp = check_moved_skill(SHIP_PR, ["references/conventions.md", "scripts/detect_context.sh"])
check("ship-pr-no-fixed-path", "~/.claude" not in sp and "CLAUDE_SKILL_DIR" not in sp and "$SKILL_DIR/scripts/detect_context.sh" in sp,
      "ship-pr must run its script through $SKILL_DIR")
check("ship-pr-script-ships", (SHIP_PR / "scripts" / "detect_context.sh").exists(), "ship-pr must ship scripts/detect_context.sh")
check("ship-pr-commits-from-file", "commit -F" in sp and "commit -m" not in sp, "ship-pr must commit with a message file")

check_moved_skill(SKILLS / "journal" / "pause-work")
check_moved_skill(SKILLS / "planning" / "weekly-planning", ["scripts/plan_week.py"])
check_moved_skill(SKILLS / "planning" / "plan-work", ["references/standard.md", "references/review-report.md", "scripts/check_plan.py"])

readme = read(README)
check("readme-validate-command", "check-config.py" in readme, "README must list check-config.py")

agents = flatten(read(AGENTS))
check("agents-documents-settings", all(phrase in agents for phrase in ["## settings", "config.md", ".bosi-skills/", "check-config.py", "~/.bosi-skills/"]),
      "AGENTS.md must give the workflow for adding a setting")

restaurant_children = re.findall(r"^(\w+):", frontmatter(templates.get("open-restaurant", "")), re.MULTILINE)
check("autogates-last", restaurant_children[-1:] == ["autoGates"], f"last open-restaurant key in template is {restaurant_children[-1:]}")
check("key-autogates-in-skill", "autogates" in read(SKILL_MD).lower() and "`open-restaurant.autoGates`" in read(SKILLS / "factory" / "open-restaurant" / "SKILL.md"), "setup SKILL.md and open-restaurant SKILL.md must name autoGates")

width = max(len(name) for name, _, _ in results)
for name, ok, detail in results:
    line = f"{'PASS' if ok else 'FAIL'}  {name.ljust(width)}"
    if detail and not ok:
        line += f"  {detail}"
    print(line)

failed = [name for name, ok, _ in results if not ok]
print(f"\n{len(results) - len(failed)}/{len(results)} checks passed")
sys.exit(1 if failed else 0)
