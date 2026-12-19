#!/usr/bin/env python3
import os
import re
import sys
import tempfile
from pathlib import Path

USAGE = (
    "usage: card.py read <card> [<section> ...] | write <card> <section> <file|-> | "
    "append <card> <section> <file|-> | set <card> <key> <value>"
)


class Fatal(Exception):
    pass


def load(path):
    try:
        return Path(path).read_text().splitlines()
    except (OSError, UnicodeDecodeError) as problem:
        raise Fatal(f"card unreadable: {problem}")


def save(path, lines):
    target = Path(path)
    text = "\n".join(lines) + "\n" if lines else ""
    handle, temp = tempfile.mkstemp(dir=str(target.parent), prefix=".card-")
    try:
        with os.fdopen(handle, "w") as out:
            out.write(text)
        os.replace(temp, target)
    except OSError as problem:
        try:
            os.unlink(temp)
        except OSError:
            pass
        raise Fatal(f"card unwritable: {problem}")


def frontmatter_end(lines):
    if not lines or lines[0].rstrip() != "---":
        return None
    for index in range(1, len(lines)):
        if lines[index].rstrip() == "---":
            return index
    return None


def sections(lines):
    end = frontmatter_end(lines)
    start = 0 if end is None else end + 1
    found = []
    fenced = False
    for index in range(start, len(lines)):
        line = lines[index]
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if not fenced and line.startswith("## "):
            found.append([line[3:].strip(), index, len(lines)])
    for position in range(len(found) - 1):
        found[position][2] = found[position + 1][1]
    return found


def section_name(name):
    return re.sub(r"^##\s+", "", name.strip())


def find(lines, name):
    name = section_name(name)
    for section in sections(lines):
        if section[0] == name:
            return section
    return None


def strip_trailing_blanks(lines):
    result = list(lines)
    while result and not result[-1].strip():
        result.pop()
    return result


def read_source(source):
    try:
        if source == "-":
            return sys.stdin.read().splitlines()
        return Path(source).read_text().splitlines()
    except (OSError, UnicodeDecodeError) as problem:
        raise Fatal(f"input unreadable: {problem}")


def cmd_read(card, names):
    lines = load(card)
    out = []
    end = frontmatter_end(lines)
    if end is not None:
        out.extend(lines[: end + 1])
    wanted = {section_name(name) for name in names}
    for name, start, stop in sections(lines):
        if name in wanted:
            out.extend(lines[start:stop])
    if out:
        sys.stdout.write("\n".join(out) + "\n")
    return 0


def append_new(lines, name, body):
    head = strip_trailing_blanks(lines)
    if head:
        head.append("")
    return head + [f"## {section_name(name)}", ""] + body


def cmd_write(card, name, source):
    lines = load(card)
    body = strip_trailing_blanks(read_source(source))
    section = find(lines, name)
    if section is None:
        save(card, append_new(lines, name, body))
        return 0
    _, start, stop = section
    replacement = [lines[start], ""] + body
    if stop < len(lines):
        replacement.append("")
    save(card, lines[:start] + replacement + lines[stop:])
    return 0


def cmd_append(card, name, source):
    lines = load(card)
    added = strip_trailing_blanks(read_source(source))
    section = find(lines, name)
    if section is None:
        save(card, append_new(lines, name, added))
        return 0
    _, start, stop = section
    body = lines[start + 1 : stop]
    core = strip_trailing_blanks(body)
    tail = body[len(core):]
    if not core:
        core = [""]
        tail = tail[1:]
    save(card, lines[: start + 1] + core + added + tail + lines[stop:])
    return 0


def split_value(rest):
    if rest[:1] in ("'", '"'):
        close = rest.find(rest[0], 1)
        while rest[0] == '"' and close > 0 and rest[close - 1] == "\\":
            close = rest.find('"', close + 1)
        if close > 0:
            return rest[close + 1 :]
    match = re.search(r"\s+#", rest)
    return rest[match.start():] if match else ""


def cmd_set(card, key, value):
    lines = load(card)
    end = frontmatter_end(lines)
    if end is None:
        raise Fatal("card has no frontmatter")
    rendered = value if value.startswith("[") else "'" + value.replace("'", "''") + "'"
    pattern = re.compile(r"^" + re.escape(key) + r":(\s*)(.*)$")
    for index in range(1, end):
        match = pattern.match(lines[index])
        if match:
            comment = split_value(match.group(2))
            lines[index] = f"{key}: {rendered}{comment}"
            save(card, lines)
            return 0
    lines.insert(end, f"{key}: {rendered}")
    save(card, lines)
    return 0


def main(argv):
    if not argv:
        print(USAGE, file=sys.stderr)
        return 2
    command, args = argv[0], argv[1:]
    try:
        if command == "read" and len(args) >= 1:
            return cmd_read(args[0], args[1:])
        if command == "write" and len(args) == 3:
            return cmd_write(*args)
        if command == "append" and len(args) == 3:
            return cmd_append(*args)
        if command == "set" and len(args) == 3:
            return cmd_set(*args)
    except Fatal as problem:
        print(f"error: {problem}", file=sys.stderr)
        return 1
    print(USAGE, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
