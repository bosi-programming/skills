#!/usr/bin/env python3
import copy
import json
import re
import sys
from pathlib import Path

USAGE = "usage: validate-line.py <line file> [--catalog <path>] [--lines <dir>] [--compact]"
FORMAT = "assembly-line/1"
START = ("task", "parent", "## Sub-issues")
SHARED_SECTIONS = ("## Decisions", "## Open Questions", "## TDD Test Mapping")
SHARED_FIELDS = ("phase", "phasesCompleted", "lastTouched")
DEFAULT_CATALOG = Path(__file__).resolve().parents[1] / "references" / "catalog.json"
DEFAULT_LINES = Path(__file__).resolve().parents[1] / "references" / "lines"
SAVED_NAME = re.compile(r"^[a-z0-9][a-z0-9-]*$")
KEPT = ("judge", "merge")
SESSION_STAGES = ("judge", "ui-review", "security-review", "review-fix")
CODE_STAGES = ("review-fix",)
REFACTOR = "refactor"
PLANNED = "plan-work"
PR_SECTION = "## PR"


def parse_args(argv):
    catalog = DEFAULT_CATALOG
    lines = DEFAULT_LINES
    compact = False
    positional = []
    args = list(argv)
    while args:
        arg = args.pop(0)
        if arg == "--catalog":
            if not args:
                return None
            catalog = Path(args.pop(0))
        elif arg == "--lines":
            if not args:
                return None
            lines = Path(args.pop(0))
        elif arg == "--compact":
            compact = True
        elif arg.startswith("--"):
            return None
        else:
            positional.append(arg)
    if len(positional) != 1:
        return None
    return Path(positional[0]), catalog, lines, compact


def is_planned(line):
    return isinstance(line, dict) and line.get("planned") == PLANNED


def error(stage, rule, message):
    return {"stage": stage, "rule": rule, "message": message}


def is_stage_item(item):
    if isinstance(item, str):
        return True
    if not isinstance(item, dict) or not isinstance(item.get("stage"), str):
        return False
    return set(item) <= {"stage", "with"} and (
        "with" not in item or isinstance(item["with"], dict)
    )


def is_group(item):
    return item == {"group": "sub-issues"}


def is_parallel(item):
    if not isinstance(item, dict) or set(item) != {"parallel"}:
        return False
    branches = item["parallel"]
    return isinstance(branches, list) and bool(branches) and all(map(is_stage_item, branches))


def is_together(item):
    if not isinstance(item, dict) or set(item) != {"together"}:
        return False
    members = item["together"]
    return isinstance(members, list) and len(members) >= 2 and all(map(is_stage_item, members))


def stage_name(item):
    return item if isinstance(item, str) else item["stage"]


def load_line(path):
    try:
        text = path.read_text()
    except OSError as problem:
        return None, [error(None, "line-parses", f"line file missing or unreadable: {problem}")]
    try:
        return json.loads(text), []
    except ValueError as problem:
        return None, [error(None, "line-parses", f"line file does not parse: {problem}")]


def is_item(item):
    return is_stage_item(item) or is_group(item) or is_parallel(item) or is_together(item)


def valid_add(entry):
    return (
        isinstance(entry, dict)
        and set(entry) == {"after", "item"}
        and isinstance(entry["after"], str)
        and bool(entry["after"])
        and is_item(entry["item"])
    )


def check_shape(line):
    if not isinstance(line, dict):
        return [error(None, "line-shape", "line must be a JSON object")]
    errors = []

    def bad(message):
        errors.append(error(None, "line-shape", message))

    if line.get("format") != FORMAT:
        bad(f"format must be {FORMAT}")
    for key in ("ticket", "name"):
        if key in line and (not isinstance(line[key], str) or not line[key]):
            bad(f"{key} must be a non-empty string")
    if "ticket" in line and "name" in line:
        bad("a line has ticket or name, not both")
    elif "ticket" not in line and "name" not in line:
        bad("ticket must be a non-empty string")
    if "planned" in line:
        if line["planned"] != PLANNED:
            bad(f"planned must be {PLANNED}")
        elif "name" in line:
            bad("a saved line has no planned")
    has_from = "from" in line
    if has_from and "stages" in line:
        bad("a line has stages or from, not both")
    if has_from and (not isinstance(line["from"], str) or not line["from"]):
        bad("from must be a non-empty string")
    if has_from and "name" in line:
        bad("a saved line has stages, not from")
    if not has_from and ("drop" in line or "add" in line):
        bad("add and drop need from")
    if "drop" in line and not (
        isinstance(line["drop"], list) and all(isinstance(v, str) for v in line["drop"])
    ):
        bad("drop must be a list of stage names")
    if "add" in line:
        if not isinstance(line["add"], list):
            bad('add must be a list of {"after": <stage>, "item": <item>}')
        else:
            for number, entry in enumerate(line["add"], 1):
                if not valid_add(entry):
                    bad(f'add item {number} must be {{"after": <stage>, "item": <item>}}')
    if has_from:
        return errors
    stages = line.get("stages")
    if not isinstance(stages, list) or not stages:
        bad("stages must be a non-empty list")
        return errors
    for number, item in enumerate(stages, 1):
        if not is_item(item):
            bad(f"item {number} is not a stage, a parallel group, a together group of two or more stages or a sub-issue group")
    return errors


def is_name_list(value):
    return value is None or (isinstance(value, list) and all(isinstance(v, str) for v in value))


def valid_entry(entry):
    if not isinstance(entry, dict) or not is_name_list(entry.get("takes")):
        return False
    body = entry.get("delivers")
    if body is not None and not (
        isinstance(body, dict) and is_name_list(body.get("sections")) and is_name_list(body.get("fields"))
    ):
        return False
    returns = entry.get("return")
    if returns is None:
        return True
    return isinstance(returns, dict) and all(isinstance(v, dict) for v in returns.values())


def load_catalog(path):
    try:
        body = json.loads(path.read_text())
    except OSError as problem:
        return None, [error(None, "catalog-parses", f"catalog missing or unreadable: {problem}")]
    except ValueError as problem:
        return None, [error(None, "catalog-parses", f"catalog does not parse: {problem}")]
    if not isinstance(body, dict) or not isinstance(body.get("stages"), dict):
        return None, [error(None, "catalog-parses", "catalog must be an object with a stages object")]
    for name, entry in body["stages"].items():
        if not valid_entry(entry):
            return None, [error(None, "catalog-parses", f"catalog stage {name} is malformed")]
    return body["stages"], []


def branches_of(item):
    if isinstance(item, dict) and "parallel" in item:
        return list(item["parallel"])
    if isinstance(item, dict) and "together" in item:
        return list(item["together"])
    if is_group(item):
        return []
    return [item]


def all_names(items):
    return [stage_name(branch) for item in items for branch in branches_of(item)]


def delivers(entry):
    body = entry.get("delivers") if isinstance(entry.get("delivers"), dict) else {}
    return set(body.get("sections") or []) | set(body.get("fields") or [])


def check_known(items, stages):
    return [
        error(name, "known-stage", f"{name} is not a stage in the catalog")
        for name in all_names(items)
        if name not in stages
    ]


def check_first_judge(items, stages, planned=False):
    if planned:
        return []
    first = items[0]
    if is_group(first) or is_parallel(first) or is_together(first):
        return [error(None, "first-judge", "the first item must be judge")]
    name = stage_name(first)
    if name not in stages or name == "judge":
        return []
    return [error(name, "first-judge", "the first item must be judge")]


def merge_index(items):
    for index, item in enumerate(items):
        if is_stage_item(item) and stage_name(item) == "merge":
            return index
        if is_together(item) and stage_name(item["together"][-1]) == "merge":
            return index
    return None


def ends_at_human_gate(items, stages):
    last = items[-1]
    if is_together(last):
        last = last["together"][-1]
    if not is_stage_item(last):
        return False
    entry = stages.get(stage_name(last))
    if not isinstance(entry, dict) or entry.get("gate") != "human":
        return False
    return not any(
        PR_SECTION in delivers(stages[name]) for name in all_names(items) if name in stages
    )


def check_merge(items, stages):
    if merge_index(items) is not None or ends_at_human_gate(items, stages):
        return []
    return [
        error(
            "merge",
            "last-gate-merge",
            "merge must be on the line at the top level, unless the line ends at a gate: human stage and no stage on it delivers ## PR",
        )
    ]


def check_auto_after_merge(items, stages):
    index = merge_index(items)
    if index is None:
        return []
    errors = []
    for item in items[index + 1:]:
        if is_group(item):
            errors.append(error(None, "auto-after-merge", "a sub-issue group comes after merge"))
            continue
        for branch in branches_of(item):
            name = stage_name(branch)
            if name not in stages:
                continue
            gate = stages[name].get("gate")
            if gate != "auto":
                errors.append(
                    error(name, "auto-after-merge", f"{name} has gate {gate} and comes after merge; only gate auto may")
                )
    return errors


def check_takes(items, stages):
    met = set(START)
    opened = False
    errors = []
    for item in items:
        if is_group(item):
            opened = True
            continue
        known = [stage_name(b) for b in branches_of(item) if stage_name(b) in stages]
        for name in known:
            own = delivers(stages[name])
            for take in stages[name].get("takes") or []:
                if opened or take in met or take in own:
                    continue
                sources = sorted(n for n, entry in stages.items() if take in delivers(entry))
                if sources:
                    detail = f"delivered by: {', '.join(sources)}"
                else:
                    detail = "no stage in the catalog delivers it"
                errors.append(
                    error(name, "takes-met", f"{name} takes {take}, which no earlier stage delivers; {detail}")
                )
            if is_together(item):
                met |= delivers(stages[name])
        for name in known:
            met |= delivers(stages[name])
    return errors


def check_returns(items, stages):
    if any(is_group(item) for item in items):
        return []
    on_line = set(all_names(items))
    errors = []
    for name in all_names(items):
        if name not in stages:
            continue
        returns = stages[name].get("return")
        if not isinstance(returns, dict):
            continue
        for verdict, target in returns.items():
            role = target.get("to") if isinstance(target, dict) else None
            if role not in on_line:
                errors.append(
                    error(name, "return-target", f"{name} returns {verdict} to {role}, which is not on the line")
                )
    return errors


def check_parallel(items, stages):
    errors = []
    shared = set(SHARED_SECTIONS) | set(SHARED_FIELDS)
    for item in items:
        if not (isinstance(item, dict) and "parallel" in item):
            continue
        names = [stage_name(b) for b in item["parallel"] if stage_name(b) in stages]
        for j, later in enumerate(names):
            for earlier in names[:j]:
                overlap = (delivers(stages[earlier]) & delivers(stages[later])) - shared
                if overlap:
                    errors.append(
                        error(
                            later,
                            "parallel-group",
                            f"{later} and {earlier} both deliver {', '.join(sorted(overlap))}",
                        )
                    )
    return errors


def check_together(items, stages):
    errors = []
    for item in items:
        if not is_together(item):
            continue
        names = [stage_name(member) for member in item["together"]]
        for position, name in enumerate(names):
            if name in SESSION_STAGES:
                errors.append(
                    error(name, "together-group", f"{name} runs in the session, not in a together group")
                )
                continue
            if name not in stages:
                continue
            gate = stages[name].get("gate")
            if gate != "auto" and position != len(names) - 1:
                errors.append(
                    error(name, "together-group", f"{name} has gate {gate}; only the last stage of a together group may")
                )
    return errors


def load_saved(name, lines_dir):
    if not SAVED_NAME.match(name):
        return None, f"from {name} is not a saved line name"
    path = Path(lines_dir) / f"{name}.json"
    try:
        saved = json.loads(path.read_text())
    except OSError:
        return None, f"from {name}: no saved line {name} in {lines_dir}"
    except ValueError:
        return None, f"from {name}: saved line {name} does not parse"
    if not (
        isinstance(saved, dict)
        and saved.get("format") == FORMAT
        and isinstance(saved.get("name"), str)
        and saved["name"]
        and isinstance(saved.get("stages"), list)
        and saved["stages"]
        and "from" not in saved
    ):
        return None, f"from {name}: saved line {name} is malformed"
    return saved, None


def anchor_names(item):
    if is_stage_item(item):
        return [stage_name(item)]
    if is_together(item):
        return [stage_name(member) for member in item["together"]]
    return []


def top_level_names(items):
    return [name for item in items for name in anchor_names(item)]


def sequence(members):
    return {"together": members} if len(members) > 1 else members[0]


def drop_names(items, dropped):
    kept = []
    for item in items:
        if is_parallel(item):
            branches = [b for b in item["parallel"] if stage_name(b) not in dropped]
            if branches:
                kept.append({"parallel": branches})
        elif is_together(item):
            members = [m for m in item["together"] if stage_name(m) not in dropped]
            if members:
                kept.append(sequence(members))
        elif is_stage_item(item) and stage_name(item) in dropped:
            continue
        else:
            kept.append(item)
    return kept


def insert_after(items, after, item):
    index = max(i for i, other in enumerate(items) if after in anchor_names(other))
    names = anchor_names(items[index])
    if names[-1] == after:
        items.insert(index + 1, item)
        return
    # The anchor is inside a group. Don't move a new stage past its successor
    # (especially merge) or silently put a session stage into a worker.
    members = items[index]["together"]
    cut = len(names) - names[::-1].index(after)
    if after == REFACTOR and is_stage_item(item) and stage_name(item) == "code-docs":
        members.insert(cut, item)
    else:
        items[index:index + 1] = [sequence(members[:cut]), item, sequence(members[cut:])]


def expand(line, lines_dir):
    source = line["from"]
    saved, problem = load_saved(source, lines_dir)
    if problem:
        return None, [error(None, "saved-line", problem)]
    stages = copy.deepcopy(saved["stages"])
    dropped = line.get("drop", [])
    present = set(all_names(stages))
    kept = tuple(name for name in KEPT if not (name == "judge" and is_planned(line)))
    errors = []
    for name in dropped:
        if name in kept:
            errors.append(error(name, "line-edit", f"{name} cannot be dropped"))
        elif name not in present:
            errors.append(error(name, "line-edit", f"{name} is not on saved line {source}"))
    if errors:
        return None, errors
    stages = drop_names(stages, set(dropped))
    for entry in line.get("add", []):
        after = entry["after"]
        if after not in top_level_names(stages):
            errors.append(
                error(after, "line-edit", f"add after {after}: {after} is not a top-level stage on the line")
            )
            continue
        insert_after(stages, after, copy.deepcopy(entry["item"]))
    if errors:
        return None, errors
    expanded = {"format": FORMAT, "ticket": line["ticket"], "stages": stages}
    if is_planned(line):
        expanded["planned"] = PLANNED
    return expanded, []


def code_stages_in(item):
    if is_group(item):
        return []
    return [stage_name(branch) for branch in branches_of(item) if stage_name(branch) in CODE_STAGES]


def starts_with_refactor(item):
    if is_together(item):
        item = item["together"][0]
    return is_stage_item(item) and stage_name(item) == REFACTOR


def check_refactor_after_review_fix(items):
    if REFACTOR not in all_names(items):
        return []
    errors = []
    for index, item in enumerate(items):
        names = code_stages_in(item)
        if not names:
            continue
        following = items[index + 1] if index + 1 < len(items) else None
        if following is not None and (
            starts_with_refactor(following) or code_stages_in(following)
        ):
            continue
        for name in names:
            errors.append(
                error(name, "refactor-after-review-fix", f"{REFACTOR} must come right after {name}")
            )
    return errors


def check_line(line, catalog_path):
    stages, errors = load_catalog(catalog_path)
    if errors:
        return errors
    items = line["stages"]
    merge_errors = check_merge(items, stages)
    return (
        check_known(items, stages)
        + check_first_judge(items, stages, is_planned(line))
        + merge_errors
        + (check_auto_after_merge(items, stages) if not merge_errors else [])
        + check_takes(items, stages)
        + check_returns(items, stages)
        + check_parallel(items, stages)
        + check_together(items, stages)
        + check_refactor_after_review_fix(items)
    )


def validate(line_path, catalog_path, lines_dir):
    line, errors = load_line(line_path)
    if errors:
        return errors, None
    errors = check_shape(line)
    if errors:
        return errors, None
    expanded = None
    if "from" in line:
        expanded, errors = expand(line, lines_dir)
        if errors:
            return errors, None
        line = expanded
    return check_line(line, catalog_path), expanded


def main(argv):
    parsed = parse_args(argv)
    if parsed is None:
        print(USAGE)
        return 2
    line_path, catalog_path, lines_dir, compact = parsed
    errors, expanded = validate(line_path, catalog_path, lines_dir)
    result = {"valid": not errors, "errors": errors}
    if expanded is not None:
        result["line"] = expanded
    if compact:
        print(json.dumps(result, separators=(",", ":"), ensure_ascii=False))
    else:
        print(json.dumps(result, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
