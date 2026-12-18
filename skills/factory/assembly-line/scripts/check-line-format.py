#!/usr/bin/env python3
import json
import re
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
SKILLS = SKILL.parents[1]
DEFAULT = SKILL / "references" / "line-format.md"
FORMAT = "assembly-line/1"

SECTIONS = {
    "marker": ("## Marker", ["```json", f'"format": "{FORMAT}"']),
    "order": ("## Stages and inputs", ["`stages`", '"stage"', '"with"', "`takes`", "`gate`", "`stage.json`"]),
    "parallel": ("## Parallel groups", ['"parallel"']),
    "together": ("## Together groups", ['"together"']),
    "latest-wins": ("## More than one line comment", ["created last"]),
    "sub-issues": ("## Sub-issue groups", ['"group"', '"sub-issues"', "`merge`"]),
    "saved": ("## Saved lines", ['"name"', '"from"', '"add"', '"drop"', '"after"', '"item"', '"planned"', "`./lines/`",
                                 "cannot be dropped", "`saved-line`", "`line-edit`"]),
}

EXAMPLES = {
    "full": "## Example: full line",
    "short": "## Example: short line",
    "parent": "## Example: parent line",
}

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))


def flatten(text):
    return " ".join(text.split()).lower()


def block(text, start):
    begin = text.find(start + "\n")
    if begin < 0:
        return None
    rest = text[begin + len(start):]
    stop = re.search(r"^## ", rest, re.MULTILINE)
    return rest[:stop.start()] if stop else rest


def stages():
    return {d.name for d in SKILLS.glob("*/*") if (d / "SKILL.md").is_file()}


def gate(name):
    path = next(SKILLS.glob(f"*/{name}/stage.json"), SKILLS / name / "stage.json")
    try:
        return json.loads(path.read_text()).get("gate")
    except (OSError, ValueError):
        return None


def names(items):
    for item in items:
        if isinstance(item, str):
            yield item
        elif isinstance(item, dict) and isinstance(item.get("stage"), str):
            yield item["stage"]
        elif isinstance(item, dict) and isinstance(item.get("parallel"), list):
            yield from names(item["parallel"])
        elif isinstance(item, dict) and isinstance(item.get("together"), list):
            yield from names(item["together"])


def top_level(items):
    for item in items:
        if isinstance(item, dict) and isinstance(item.get("together"), list):
            yield list(names(item["together"]))
        elif isinstance(item, dict) and isinstance(item.get("parallel"), list):
            yield []
        else:
            yield list(names([item]))


def check_sections(text):
    for name, (heading, phrases) in SECTIONS.items():
        body = block(text, heading)
        if body is None:
            check(f"section-{name}", False, f"no {heading} section")
            continue
        lowered = flatten(body)
        missing = [phrase for phrase in phrases if phrase.lower() not in lowered]
        check(f"section-{name}", not missing, f"missing: {missing}")


def parse(name, body):
    fence = re.search(r"```json\n(.*?)\n```", body, re.DOTALL)
    if not fence:
        check(f"{name}-parses", False, "no ```json block")
        return None
    try:
        line = json.loads(fence.group(1))
    except ValueError as error:
        check(f"{name}-parses", False, str(error))
        return None
    ok = isinstance(line, dict) and isinstance(line.get("stages"), list)
    check(f"{name}-parses", ok, "must be an object with a stages list")
    return line if ok else None


def check_line(name, line):
    items = line["stages"]
    check(f"{name}-format", line.get("format") == FORMAT, f"format is {line.get('format')!r}, want {FORMAT!r}")
    check(f"{name}-ticket", isinstance(line.get("ticket"), str) and line["ticket"], "ticket missing")
    check(f"{name}-first-judge", items[:1] == ["judge"], "the first stage must be judge")
    groups = list(top_level(items))
    at = next((index for index, group in enumerate(groups) if "merge" in group), None)
    check(f"{name}-has-merge", at is not None, "merge missing from the top level")
    unknown = sorted(set(names(items)) - stages())
    check(f"{name}-known-stages", not unknown, f"not a skill under skills/: {unknown}")
    after = list(names(items[at + 1:])) if at is not None else []
    human = [stage for stage in after if gate(stage) != "auto"]
    check(f"{name}-auto-after-merge", not human, f"not gate auto after merge: {human}")
    return items


def check_examples(text):
    for name, heading in EXAMPLES.items():
        body = block(text, heading)
        if body is None:
            if name != "parent":
                check(f"example-{name}", False, f"no {heading} section")
            continue
        check(f"example-{name}", True)
        line = parse(name, body)
        if line is None:
            continue
        items = check_line(name, line)
        if name == "full":
            check("full-has-parallel", any(isinstance(i, dict) and "parallel" in i for i in items),
                  "the full line must hold a parallel group")
        if name == "parent":
            check("parent-has-group", {"group": "sub-issues"} in items, 'the parent line must hold {"group": "sub-issues"}')


def check_from_example(text):
    heading = "## Example: line from a saved line"
    body = block(text, heading)
    if body is None:
        check("example-from", False, f"no {heading} section")
        return
    fence = re.search(r"```json\n(.*?)\n```", body, re.DOTALL)
    if not fence:
        check("example-from", False, "no ```json block")
        return
    try:
        line = json.loads(fence.group(1))
    except ValueError as error:
        check("example-from", False, str(error))
        return
    if not isinstance(line, dict) or not isinstance(line.get("from"), str):
        check("example-from", False, "must be an object with a string from")
        return
    if "stages" in line:
        check("example-from", False, "must not hold stages")
        return
    saved = SKILL / "references" / "lines" / f"{line['from']}.json"
    check("example-from", saved.is_file(), f"no saved line {line['from']!r}")


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT
    check("exists", path.is_file(), f"{path} missing")
    if path.is_file():
        text = path.read_text()
        check_sections(text)
        check_examples(text)
        check_from_example(text)
    width = max(len(name) for name, _, _ in results)
    for name, ok, detail in results:
        line = f"{'PASS' if ok else 'FAIL'}  {name.ljust(width)}"
        if detail and not ok:
            line += f"  {detail}"
        print(line)
    failed = [name for name, ok, _ in results if not ok]
    print(f"\n{len(results) - len(failed)}/{len(results)} checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
