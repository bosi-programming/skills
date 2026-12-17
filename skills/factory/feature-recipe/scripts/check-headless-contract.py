#!/usr/bin/env python3
"""Falsify the mechanical claims feature-recipe's headless mode makes.

Offline, stdlib only. Checks that the run record is documented once and carried
by every file that writes it, that a run is told to cross phase boundaries, that
the interactive endings survived, that the earlier stdout handoff and the
contradictory phase-end footer have not crept back, that Reading the Recipe
still gates grill-me behind its grill-or-skip call, and that the README still
describes the skills that exist. Exits non-zero if any check fails.
"""

import re
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
REPO = SKILL.parents[2]
PHASES = SKILL / "phases"
EVALUATE = REPO / "skills" / "factory" / "evaluate-ticket" / "SKILL.md"
PLAN_CODE = REPO / "skills" / "factory" / "plan-code" / "SKILL.md"
TEST = REPO / "skills" / "factory" / "test" / "SKILL.md"
CODE = REPO / "skills" / "factory" / "code" / "SKILL.md"
PREPARE_PR = REPO / "skills" / "factory" / "prepare-pr" / "SKILL.md"
CODE_DOCS = REPO / "skills" / "factory" / "code-docs" / "SKILL.md"
CONTRACT = SKILL / "references" / "headless.md"
TEMPLATE = SKILL / "references" / "recipe-card-template.md"
SKILL_MD = SKILL / "SKILL.md"
README = REPO / "README.md"

RUN_FIELDS = ["runStatus", "runNext", "runQuestion"]
RUN_STATUSES = ["running", "terminal", "needs-input", "blocked"]
HEADLESS = {
    1: "evaluate-ticket",
    2: "plan-code",
    3: "code",
    5: "plating",
    6: "code-docs",
}
HANDOFF = {
    1: "../plan-code/SKILL.md",
    2: "../test/SKILL.md",
    3: "../refactor/SKILL.md",
    5: "../code-docs/SKILL.md",
}
# Strings that must not come back: the stdout routing line the card replaced,
# and the stale Claude Code footer b972f03 added to phases 2 and 4.
FORBIDDEN = [
    "RECIPE phase=",
    "nextStepFile",
    "tech spec",
    "CRITICAL STEP COMPLETION NOTE",
    "Menu Handling Logic",
    "EXECUTION RULES",
]
INTERACTIVE_ENDINGS = {
    0: r"New session / Continue",
    1: r"Continue here \(recommended\)",
    2: r"New session \(recommended\)",
    3: r"New session \(recommended\)",
    5: r"New session \(recommended\)",
    6: r"Don't offer a New session",
}
NUMBER_WORDS = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
    "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16,
    "seventeen": 17, "eighteen": 18, "nineteen": 19, "twenty": 20, "thirty": 30, "forty": 40,
}

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))


def phase_path(number):
    if number == 1:
        return EVALUATE
    if number == 2:
        return PLAN_CODE
    if number in (3, 4):
        return CODE
    if number == 5:
        return PREPARE_PR
    if number == 6:
        return CODE_DOCS
    hits = sorted(PHASES.glob(f"phase-{number}-*.md"))
    return hits[0] if len(hits) == 1 else None


def phase_text(number):
    path = phase_path(number)
    return path.read_text() if path and path.exists() else ""


# --- the contract says what the card says ---------------------------------

check("contract-exists", CONTRACT.exists(), f"{CONTRACT} missing")
contract_text = CONTRACT.read_text() if CONTRACT.exists() else ""

missing = [f for f in RUN_FIELDS if f not in contract_text]
check("contract-declares-record", not missing, f"undocumented fields: {missing}")

missing = [s for s in RUN_STATUSES if s not in contract_text]
check("contract-declares-run-statuses", not missing, f"undocumented: {missing}")

check(
    "contract-puts-record-on-card",
    "frontmatter" in contract_text and "prints" in contract_text,
    "the record lives in the frontmatter, not in what the run prints",
)

check(
    "contract-runs-to-the-end",
    "phase boundary" in contract_text and "unattended:" in contract_text,
    "a run crosses phase boundaries and logs the calls it took alone",
)

check(
    "contract-answers-taken-questions",
    "`answer: unattended — <recommendation>`" in contract_text,
    "a recommendation taken alone fills the question's answer, so follow-ups does not count it twice",
)

# --- nothing routes through stdout any more -------------------------------

offenders = []
for path in sorted(PHASES.glob("*.md")) + [EVALUATE, PLAN_CODE, TEST, CODE, PREPARE_PR, CODE_DOCS, SKILL_MD, CONTRACT, TEMPLATE]:
    text = path.read_text() if path.exists() else ""
    for needle in FORBIDDEN:
        if needle in text:
            offenders.append(f"{path.name}: {needle!r}")
check("no-stdout-handoff", not offenders, "; ".join(offenders))

# --- the interactive path is untouched ------------------------------------

offenders = []
for number, pattern in INTERACTIVE_ENDINGS.items():
    path = phase_path(number) if number else PHASES / "phase-0-start.md"
    if path is None or not path.exists() or not re.search(pattern, path.read_text()):
        offenders.append(f"phase-{number}: /{pattern}/")
check("interactive-endings-intact", not offenders, "; ".join(offenders))

# --- headless surface exists where the card says it does ------------------

ok, detail = True, []
for number in HEADLESS:
    text = phase_text(number)
    if not re.search(r"^#+ .*headless", text, re.M | re.I):
        ok, detail = False, detail + [f"phase-{number}: no Headless heading"]
    if "### Ending a run" not in text:
        ok, detail = False, detail + [f"phase-{number}: no ending rules"]
    if "runNext" not in text:
        ok, detail = False, detail + [f"phase-{number}: does not write the run record"]
check("headless-sections", ok, "; ".join(detail))

ok, detail = True, []
for number, handoff in HANDOFF.items():
    if handoff not in phase_text(number):
        ok, detail = False, detail + [f"phase-{number}: does not hand off to {handoff}"]
if "terminal" not in phase_text(6):
    ok, detail = False, detail + ["phase-6: does not end the run"]
check("phases-hand-off", ok, "; ".join(detail))

phase1_text = phase_text(1)
phase2_text = phase_text(2)

missing = [s for s in ["**Complex**", "**Undefined**"] if s not in phase1_text]
check(
    "phase1-grill-gate",
    not missing and re.search(r"[Uu]nsure[^\n]*grill", phase1_text),
    f"phase-1 missing gate triggers {missing} or the unsure-means-grill rule",
)

tasting_headless = phase_text(3).split("\n## Headless", 1)[-1]
check(
    "tasting-review-headless",
    "better-code-review" in tasting_headless and "--headless" in tasting_headless,
    "code ## Headless must run better-code-review with --headless",
)

missing = [s for s in ["grill-me skipped:", "grill it"] if s not in phase1_text]
check("phase1-skip-path", not missing, f"phase-1 missing skip path: {missing}")

check(
    "phase1-headless-gate",
    "unattended: grill-me skipped" in phase1_text,
    "phase-1 Headless must log a skipped grill",
)

check(
    "phase2-grill-agnostic",
    "`grill-me` again" not in phase2_text,
    "phase-2 still assumes grill-me ran in phase 1",
)

check(
    "recipe-no-code-visualizer",
    not [n for n in range(7) if "visualiz" in phase_text(n).lower()],
    "phases must not run code-visualizer",
)

check(
    "phase6-work-summary",
    "`work-summary`" in phase_text(6) and "unattended: work-summary skipped" in phase_text(6),
    "phase-6 must run work-summary when the skill exists, and log a headless skip",
)

check(
    "contract-names-grill-gate",
    "grill-or-skip" in contract_text,
    "references/headless.md must name the grill-or-skip checkpoint",
)

skill_text = SKILL_MD.read_text() if SKILL_MD.exists() else ""
check(
    "skill-points-at-contract",
    "--headless" in skill_text and "references/headless.md" in skill_text,
    "SKILL.md must name the flag and the contract file",
)

ok, detail = True, []
for needle in ["--headless", "runStatus"]:
    text = (PHASES / "phase-0-start.md").read_text()
    if needle not in text:
        ok, detail = False, detail + [f"phase-0: missing {needle!r}"]
check("phase0-headless-entry", ok, "; ".join(detail))

resume = (PHASES / "phase-0-start.md").read_text().split("## 0. Headless invocations", 1)[-1].split("\n## 1.", 1)[0]
missing = [s for s in ["answered", "`runQuestion`", "`runStatus: running`", "driver:", "stop again"] if s not in resume]
check("phase0-answered-question", not missing, f"phase-0 section 0 must say how a resume treats an answered question: {missing}")

phase0_text = (PHASES / "phase-0-start.md").read_text()
missing = [s for s in ["`../../evaluate-ticket/SKILL.md`", "`reading-the-recipe`", "`evaluate-ticket`", "`phase-1-reading-the-recipe.md`"] if s not in phase0_text]
check("phase0-routes-evaluate-ticket", not missing, f"phase-0 missing: {missing}")

missing = [s for s in ["`../../plan-code/SKILL.md`", "`plan-code`", "`mise-en-place`", "`phase-2-mise-en-place.md`"] if s not in phase0_text]
check("phase0-routes-plan-code", not missing, f"phase-0 missing: {missing}")

missing = [s for s in ["`../../prepare-pr/SKILL.md`", "`prepare-pr`", "`plating`", "`phase-5-plating.md`"] if s not in phase0_text]
check("phase0-routes-prepare-pr", not missing, f"phase-0 missing: {missing}")

missing = [s for s in ["`../../test/SKILL.md`", "`test`", "`phase-3-cooking.md`"] if s not in phase0_text]
check("phase0-routes-test", not missing, f"phase-0 missing: {missing}")

missing = [s for s in ["`../../code/SKILL.md`", "`code`", "`phase-3-cooking.md`", "`phase-4-tasting.md`", "`cooking`"] if s not in phase0_text]
check("phase0-routes-code", not missing, f"phase-0 missing: {missing}")

missing = [s for s in ["`../../code-docs/SKILL.md`", "`code-docs`", "`documentation`", "`phase-6-documentation.md`"] if s not in phase0_text]
check("phase0-routes-code-docs", not missing, f"phase-0 missing: {missing}")

test_text = TEST.read_text() if TEST.exists() else ""
test_headless = test_text.split("\n## Headless", 1)[-1] if "\n## Headless" in test_text else ""
missing = [s for s in ["### Ending a run", "runNext", "`../code/SKILL.md`"] if s not in test_headless]
check("test-headless", not missing, f"test ## Headless missing: {missing}")

rows = [line for line in phase0_text.splitlines() if line.startswith("|")]
evaluate_row = next((r for r in rows if r.startswith("| `evaluate-ticket`")), "")
plan_row = next((r for r in rows if r.startswith("| `plan-code`")), "")
check("phase0-row-evaluate-ticket", "`../../plan-code/SKILL.md`" in evaluate_row,
      f"evaluate-ticket row must route to plan-code: {evaluate_row!r}")
check("phase0-row-plan-code", "`../../test/SKILL.md`" in plan_row,
      f"plan-code row must route to test: {plan_row!r}")
test_row = next((r for r in rows if r.startswith("| `test`")), "")
check("phase0-row-test", "`../../code/SKILL.md`" in test_row,
      f"test row must route to code: {test_row!r}")
cooking_row = next((r for r in rows if r.startswith("| `cooking`")), "")
check("phase0-row-cooking", "`../../code/SKILL.md`" in cooking_row,
      f"cooking row must route to code: {cooking_row!r}")
tasting_row = next((r for r in rows if r.startswith("| `tasting`")), "")
prepare_row = next((r for r in rows if r.startswith("| `prepare-pr`")), "")
check("phase0-row-tasting", "`../../refactor/SKILL.md`" in tasting_row,
      f"tasting row must route to refactor: {tasting_row!r}")
refactor_row = next((r for r in rows if r.startswith("| `refactor`")), "")
check("phase0-row-refactor", "`../../prepare-pr/SKILL.md`" in refactor_row,
      f"refactor row must route to prepare-pr: {refactor_row!r}")
check("phase0-row-prepare-pr", "`../../prepare-pr/SKILL.md`" in prepare_row and "`../../code-docs/SKILL.md`" in prepare_row
      and "any chunk still not `opened`" in prepare_row and "otherwise" in prepare_row,
      f"prepare-pr row must route to prepare-pr and code-docs: {prepare_row!r}")

template_text = TEMPLATE.read_text() if TEMPLATE.exists() else ""
missing = [f for f in ["runMode:"] + [f + ":" for f in RUN_FIELDS] if f not in template_text]
check("template-carries-record", not missing and "## Open Questions" in template_text,
      f"template missing: {missing}")
check(
    "template-knows-waiting-states",
    "needs-input" in template_text and "blocked" in template_text,
    "runStatus must document the states a run stops in",
)

# --- the README describes the repo that exists ----------------------------

readme = README.read_text() if README.exists() else ""
names = sorted(p.parent.name for p in (REPO / "skills").glob("*/*/SKILL.md"))
absent = [name for name in names if name not in readme]
check("readme-names-every-skill", not absent, f"missing from README: {absent}")

match = re.search(r"\b([A-Za-z]+(?:-[A-Za-z]+)?) Claude Code skills\b", readme)
if not match:
    check("readme-skill-count", False, "no '<Word> Claude Code skills' sentence")
else:
    counted = sum(NUMBER_WORDS.get(part, 0) for part in match.group(1).lower().split("-")) or None
    check("readme-skill-count", counted == len(names),
          f"README says {match.group(1)}, repo has {len(names)}")

check("readme-documents-headless", "headless" in readme.lower(), "README must mention headless mode")
check("readme-documents-checker", "check-headless-contract" in readme, "README must name the checker")

STAGE_READ = re.compile(r"Read `(?:\.\./)+(?:factory/)?feature-recipe/references/headless\.md`|headless\.md` holds the rules for a headless run\.\s+Read it")
for path in sorted((REPO / "skills").glob("*/*/SKILL.md")):
    if path == SKILL_MD:
        continue
    check(f"stage-does-not-load-contract:{path.parent.name}", not STAGE_READ.search(path.read_text()),
          "a stage links headless.md and lists its own rules; the driver loads the contract")

# --- report ---------------------------------------------------------------

width = max(len(name) for name, _, _ in results)
for name, ok, detail in results:
    line = f"{'PASS' if ok else 'FAIL'}  {name.ljust(width)}"
    if detail and not ok:
        line += f"  {detail}"
    print(line)

failed = [name for name, ok, _ in results if not ok]
print(f"\n{len(results) - len(failed)}/{len(results)} checks passed")
sys.exit(1 if failed else 0)
