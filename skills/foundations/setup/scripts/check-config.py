import json
import re
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
SKILLS = SKILL.parents[1]
REPO = SKILLS.parent
SKILL_MD = SKILL / "SKILL.md"
CONFIG_MD = SKILL / "references" / "config.md"
TEMPLATE = SKILL / "assets" / "bosi-skills.md"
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
    "recipe-relay.reviewState": "In Review",
    "recipe-relay.doneState": "Done",
    "recipe-relay.uiReviewerModel": "''",
    "a11y-check.devCommand": "''",
    "a11y-check.baseUrl": "''",
    "recipe-relay.routineModel": "''",
    "assembly-line.codingModel": "''",
    "assembly-line.routineModel": "''",
    "assembly-line.uiReviewerModel": "''",
    "assembly-line.reviewState": "In Review",
    "assembly-line.doneState": "Done",
    "assembly-line.runLog": "~/.bosi-skills/runs.jsonl",
"assembly-line.lineFile": "{cardsDir}/{ticket}.line.json",
"assembly-line.lineDestination": "ticket",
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
    SKILLS / "factory" / "recipe-relay" / "SKILL.md": ["recipe-relay.codingModel", "recipe-relay.routineModel", "recipe-relay.reviewState", "recipe-relay.doneState"],
    SKILLS / "factory" / "assembly-line" / "SKILL.md": [key for key in KEYS if key.startswith("assembly-line.")] + ["feature-recipe.cardsDir"],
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
    SKILLS / "factory" / "open-restaurant" / "SKILL.md": [key for key in KEYS if key.startswith("open-restaurant.")],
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


def nested_keys(yaml_text):
    keys, section = set(), None
    for line in yaml_text.splitlines():
        top = re.match(r"^([A-Za-z0-9-]+):\s*$", line)
        child = re.match(r"^  ([A-Za-z]+):", line)
        if top:
            section = top.group(1)
        elif child and section:
            keys.add(f"{section}.{child.group(1)}")
    return keys


def links_from(path, text):
    return [(path.parent / target).resolve() for target in re.findall(r"`(\.\.?/[^`\s]+\.md)`", text)]


skill = read(SKILL_MD)
config = read(CONFIG_MD)
template = read(TEMPLATE)

check("setup-skill-exists", re.search(r"^name: setup$", skill, re.MULTILINE), "skills/foundations/setup/SKILL.md must declare name: setup")
check("setup-points-at-contract", "`./references/config.md`" in skill and "`./assets/bosi-skills.md`" in skill,
      "setup must name ./references/config.md and ./assets/bosi-skills.md")

flat = flatten(config)
check("config-names-file", "`.bosi-skills.md`" in config, "config.md must name .bosi-skills.md")
check("config-lookup-order", re.search(r"current folder.*\$home.*default", flat), "config.md must give the order: current folder, $HOME, default")
check("config-per-key", "each setting" in flat, "config.md must say each setting falls back on its own")
missing = [key for key, default in KEYS.items() if f"`{key}`" not in config or f"`{default}`" not in config]
check("config-documents-keys", not missing, f"undocumented key or default: {missing}")

NONE_DETAIL = "{} must name `none` for feature-recipe.docsDestination"
config_row = next((line for line in config.splitlines() if line.lstrip().startswith("| `feature-recipe.docsDestination`")), "")
check("docs-destination-none:config", "`none`" in config_row, NONE_DETAIL.format("config.md"))
template_item = re.search(r"^- `feature-recipe\.docsDestination`.*?(?=^- |\Z)", template, re.MULTILINE | re.DOTALL)
check("docs-destination-none:template", bool(template_item) and "`none`" in template_item.group(0), NONE_DETAIL.format("bosi-skills.md"))
setup_step = next((line for line in skill.splitlines() if re.match(r"^\s*c\. Where feature docs go", line)), "")
check("docs-destination-none:setup", "`none`" in setup_step, NONE_DETAIL.format("setup SKILL.md"))

keys = nested_keys(frontmatter(template))
missing = [key for key in KEYS if key not in keys]
check("template-carries-keys", not missing, f"template frontmatter lacks: {missing}")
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
    check(f"section-documented:{name}", f"`{heading}`" in config, f"config.md must name the `{heading}` section")
    check(f"section-in-template:{name}", re.search(rf"^{heading}$", template, re.MULTILINE), f"template body lacks {heading}")
    check(f"section-asked:{name}", f"`{heading}`" in skill, f"setup must ask for the `{heading}` section")
    check(f"section-read:{name}", f"`{heading}`" in read(path), f"{path.relative_to(SKILLS).as_posix()} must read the `{heading}` section")

for path, link in ((SKILLS / "factory" / "feature-recipe" / "phases" / "phase-0-start.md", "../../../foundations/setup/references/config.md"),
                   (SKILLS / "factory" / "code-docs" / "SKILL.md", "../../foundations/setup/references/config.md")):
    check(f"no-whole-config-read:{path.parent.name}/{path.name}", path.exists() and f"Read `{link}`" not in read(path),
          "the stage lists its keys, so it must not open config.md")
check("config-says-read-by-key", "grep -n -a8" in flat, "config.md must give the lookup that reads one skill's keys")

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
check("agents-documents-settings", all(phrase in agents for phrase in ["## settings", "config.md", "bosi-skills.md", "check-config.py", "~/.bosi-skills.md"]),
      "AGENTS.md must give the workflow for adding a setting")

restaurant_keys = re.search(r"^open-restaurant:\n((?:[ \t]+.*\n)+)", template, re.MULTILINE)
restaurant_children = re.findall(r"^[ \t]+(\w+):", restaurant_keys.group(1), re.MULTILINE) if restaurant_keys else []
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
