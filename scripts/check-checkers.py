#!/usr/bin/env python3
"""Hold every skill checker to structure, not wording.

A checker may require code, a path, a flag, a heading or a number in a skill's
text: things another file, a script or a log reader depends on. It may not
require a plain-English phrase, which freezes the prose and blocks every edit
that says the same thing in fewer words. The one exception is `check_rule`,
kept for rules that guard a one-way door: merging, pushing, deleting, approving
for a person, credentials, production and migrations. Offline, stdlib only.
"""

import ast
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
STRUCTURAL = re.compile(r"`|^\s*#|\d|^--|^[\w.-]+/|[\w-]+\.(?:md|py|json|ya?ml|mjs|js|ts|html)\b|^\S*[-_:|=<>{}\[\]/]\S*$")
DOOR = r"(merg\w*|push\w*|force\w*|delet\w*|approv\w*|credential\w*|production|migration\w*|secret\w*|ready|draft\w*)"
GUARD = r"(never|no|not|nothing|without|unless|only|anything but)"
ONE_WAY = re.compile(rf"\b{GUARD}\b.*\b{DOOR}\b|\b{DOOR}\b.*\b{GUARD}\b", re.I)


UNTOUCHED = {"recipe-relay"}


def checkers(root):
    return sorted(p for p in (root / "skills").rglob("check*.py")
                  if "__pycache__" not in p.parts and not UNTOUCHED & set(p.parts))


def literals(call):
    for arg in call.args[2:]:
        if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
            yield arg.value


def problems(path):
    found = []
    for node in ast.walk(ast.parse(path.read_text())):
        if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Name):
            continue
        if node.func.id == "check_all":
            found += [f"{path.relative_to(REPO)}:{node.lineno} prose {phrase!r}"
                      for phrase in literals(node) if not STRUCTURAL.search(phrase)]
        elif node.func.id == "check_rule":
            found += [f"{path.relative_to(REPO)}:{node.lineno} check_rule without a one-way door {phrase!r}"
                      for phrase in literals(node) if not ONE_WAY.search(phrase)]
    return found


def main():
    found = [line for path in checkers(REPO) for line in problems(path)]
    for line in found:
        print(f"FAIL  {line}")
    print(f"\n{len(found)} prose assertions in {len(checkers(REPO))} checkers")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
