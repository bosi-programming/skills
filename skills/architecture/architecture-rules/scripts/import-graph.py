#!/usr/bin/env python3
import argparse
import json
import os
import re
import sys
from pathlib import Path

SKIP = {"node_modules", "dist", "build", "out", "coverage", "venv", "__pycache__", "target", "vendor", "bower_components"}
JS = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".mts", ".cts", ".vue", ".svelte"}
PY = {".py"}
MAX_EXAMPLES = 3

JS_PATTERNS = [
    re.compile(r"\b(?:import|export)\s[^'\"`;]*?\bfrom\s*['\"]([^'\"]+)['\"]", re.DOTALL),
    re.compile(r"\bimport\s*['\"]([^'\"]+)['\"]"),
    re.compile(r"\brequire\(\s*['\"]([^'\"]+)['\"]\s*\)"),
    re.compile(r"\bimport\(\s*['\"]([^'\"]+)['\"]\s*\)"),
]
PY_FROM = re.compile(r"^\s*from\s+(\.*)([\w.]*)\s+import\b")
PY_IMPORT = re.compile(r"^\s*import\s+([\w.,\s]+?)\s*(?:#.*)?$")


def parse_args():
    parser = argparse.ArgumentParser(description="Count imports between the folders of a codebase.")
    parser.add_argument("--compact", action="store_true", help="print JSON on one line")
    parser.add_argument("root")
    parser.add_argument("--depth", type=int, default=1)
    parser.add_argument("--alias", action="append", default=[], help="prefix=path, path relative to root")
    parser.add_argument("--exclude", default="", help="comma-separated folder names to skip")
    return parser.parse_args()


def skipped(name, extra):
    return name.startswith(".") or name in SKIP or name in extra


def source_files(root, extra):
    for folder, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if not skipped(d, extra))
        for name in sorted(files):
            path = Path(folder) / name
            if path.suffix in JS or path.suffix in PY:
                yield path


def package_names(root, extra):
    names = {}
    for folder, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if not skipped(d, extra)]
        if "package.json" in files and Path(folder) != root:
            try:
                name = json.loads((Path(folder) / "package.json").read_text(encoding="utf-8")).get("name")
            except (ValueError, OSError):
                name = None
            if name:
                names[name] = Path(folder).relative_to(root).as_posix()
    return names


def unit_of(root, relative, depth):
    if relative in ("", "."):
        return "."
    parts = Path(relative).parts
    if len(parts) < depth:
        return "."
    head = Path(*parts[:depth])
    return head.as_posix() if (root / head).is_dir() else "."


def inside(relative):
    return relative not in ("..",) and not relative.startswith("../")


def resolve_js(spec, file_dir, aliases, packages):
    if spec in (".", "..") or spec.startswith("./") or spec.startswith("../"):
        return os.path.normpath(os.path.join(file_dir, spec))
    for prefix, target in aliases:
        if spec.startswith(prefix):
            return os.path.normpath(os.path.join(target, spec[len(prefix):]))
    best = None
    for name, folder in packages.items():
        if (spec == name or spec.startswith(name + "/")) and (best is None or len(name) > len(best[0])):
            best = (name, folder)
    if best:
        return os.path.normpath(os.path.join(best[1], spec[len(best[0]):].lstrip("/")))
    return None


def python_module(root, dotted):
    parts = [p for p in dotted.split(".") if p]
    while parts:
        candidate = Path(*parts)
        if (root / candidate).is_dir() or (root / candidate).with_suffix(".py").is_file():
            return candidate.as_posix()
        parts = parts[:-1]
    return None


def js_imports(text):
    for pattern in JS_PATTERNS:
        for match in pattern.finditer(text):
            yield text.count("\n", 0, match.start(1)) + 1, match.group(1)


def py_imports(root, text, file_dir):
    for number, line in enumerate(text.splitlines(), start=1):
        found = PY_FROM.match(line)
        if found:
            dots, module = found.groups()
            if dots:
                base = Path(file_dir)
                for _ in range(len(dots) - 1):
                    base = base.parent
                target = os.path.normpath((base / module.replace(".", "/")).as_posix()) if module else base.as_posix()
                yield number, dots + module, target
            else:
                target = python_module(root, module)
                if target:
                    yield number, module, target
            continue
        found = PY_IMPORT.match(line)
        if found:
            for item in found.group(1).split(","):
                module = item.strip().split(" ")[0]
                target = python_module(root, module) if module else None
                if target:
                    yield number, module, target


def cycles(units, edges):
    graph = {unit: sorted({e["to"] for e in edges if e["from"] == unit}) for unit in units}
    index, low, stack, on_stack, found, counter = {}, {}, [], set(), [], [0]

    def visit(node):
        index[node] = low[node] = counter[0]
        counter[0] += 1
        stack.append(node)
        on_stack.add(node)
        for nxt in graph.get(node, []):
            if nxt not in index:
                visit(nxt)
                low[node] = min(low[node], low[nxt])
            elif nxt in on_stack:
                low[node] = min(low[node], index[nxt])
        if low[node] == index[node]:
            group = []
            while True:
                member = stack.pop()
                on_stack.discard(member)
                group.append(member)
                if member == node:
                    break
            if len(group) > 1:
                found.append(sorted(group))

    for unit in sorted(graph):
        if unit not in index:
            visit(unit)
    return sorted(found)


def main():
    args = parse_args()
    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"{args.root} is not a folder", file=sys.stderr)
        return 2
    extra = {name.strip() for name in args.exclude.split(",") if name.strip()}
    aliases = []
    for item in args.alias:
        prefix, _, target = item.partition("=")
        aliases.append((prefix, target or "."))
    aliases.sort(key=lambda pair: -len(pair[0]))
    packages = package_names(root, extra)

    units = set()
    counts = {}
    for path in source_files(root, extra):
        relative = path.relative_to(root).as_posix()
        file_dir = os.path.dirname(relative) or "."
        source_unit = unit_of(root, relative, args.depth)
        units.add(source_unit)
        text = path.read_text(encoding="utf-8", errors="replace")
        if path.suffix in PY:
            found = py_imports(root, text, file_dir)
        else:
            found = ((n, s, resolve_js(s, file_dir, aliases, packages)) for n, s in js_imports(text))
        for number, spec, target in found:
            if not target or not inside(target):
                continue
            target_unit = unit_of(root, target, args.depth)
            if target_unit == source_unit:
                continue
            entry = counts.setdefault((source_unit, target_unit), {"count": 0, "examples": []})
            entry["count"] += 1
            if len(entry["examples"]) < MAX_EXAMPLES:
                entry["examples"].append(f"{relative}:{number} {spec}")

    edges = [{"from": s, "to": t, **counts[(s, t)]} for s, t in sorted(counts)]
    for _, target in counts:
        units.add(target)
    ordered = sorted(units)
    result = {"root": str(root), "depth": args.depth, "units": ordered, "edges": edges,
              "cycles": cycles(ordered, edges)}
    options = {"separators": (",", ":"), "ensure_ascii": False} if args.compact else {"indent": 2}
    print(json.dumps(result, **options))
    return 0


if __name__ == "__main__":
    sys.exit(main())
