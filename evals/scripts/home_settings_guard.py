#!/usr/bin/env python3
"""PreToolUse hook for scenario trials: deny any call that reaches the
settings folder or ~/.claude in the real $HOME, so a trial runs on defaults
and a without-arm run cannot read the installed skills. Each argument is one
more path to deny, such as the skills repo."""

import json
import sys
from pathlib import Path

HOME_DIRS = (".bosi-skills", ".claude")
HOME_FORMS = tuple(f"{root}/{d}" for d in HOME_DIRS for root in (str(Path.home()), "~", "$HOME", "${HOME}"))


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from strings(v)


def main():
    event = json.load(sys.stdin)
    forms = HOME_FORMS + tuple(sys.argv[1:])
    if any(form in s for s in strings(event.get("tool_input", {})) for form in forms):
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": "This run cannot read $HOME/.bosi-skills or $HOME/.claude. Use the project's files or the defaults.",
        }}))


if __name__ == "__main__":
    main()
