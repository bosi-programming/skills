#!/usr/bin/env python3
"""Write the skill indexes opencode's `skills.urls` fetch, or check they are current.

opencode reads a skill list from `<url>/index.json` and downloads every file of
every entry relative to `<url>/<name>/`, so each index has to name each file a
skill carries and carry a version that changes when those files do — otherwise a
published skill goes stale without saying so. Skills live in one folder per
plugin under `skills/`, and each plugin folder gets its own `index.json`, which
https://raw.githubusercontent.com/bosi-programming/skills/main/skills/<plugin>/index.json
serves. Offline, stdlib only. Exits non-zero under `--check` when an index no
longer matches the tree, and prints which skills drifted.
"""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SKILLS = REPO / "skills"
INDEX = "index.json"
SKILL_MD = "SKILL.md"


def skill_dirs(plugin):
    """Every directory in a plugin folder that is a skill, in name order."""
    return sorted((d for d in plugin.iterdir() if (d / SKILL_MD).is_file()), key=lambda d: d.name)


def plugin_dirs(root):
    """Every folder under `skills/` that holds at least one skill, in name order."""
    return sorted((d for d in root.iterdir() if d.is_dir() and skill_dirs(d)), key=lambda d: d.name)


def tracked_files(directory):
    """Files git tracks under the directory, or None outside a git tree."""
    run = subprocess.run(["git", "-C", str(directory), "ls-files", "--cached", "-z", "--", "."],
                         capture_output=True, text=True)
    if run.returncode != 0:
        return None
    return [directory / name for name in run.stdout.split("\0") if name]


def files_of(directory):
    """Every file the skill carries, SKILL.md first, then paths in name order."""
    found = tracked_files(directory)
    if found is None:
        found = directory.rglob("*")
    relative = sorted(p.relative_to(directory).as_posix()
                      for p in found
                      if p.is_file() and "__pycache__" not in p.relative_to(directory).parts)
    return [SKILL_MD] + [path for path in relative if path != SKILL_MD]


def version_of(directory):
    """A short digest over the skill's paths and bytes, so any edit moves it."""
    digest = hashlib.sha256()
    for path in files_of(directory):
        digest.update(path.encode())
        digest.update(b"\0")
        digest.update((directory / path).read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()[:12]


def build(root=SKILLS):
    return {plugin.name: {"skills": [
        {"name": directory.name, "files": files_of(directory), "version": version_of(directory)}
        for directory in skill_dirs(plugin)
    ]} for plugin in plugin_dirs(root)}


def render(index):
    return json.dumps(index, indent=2) + "\n"


def drift(path, index):
    if not path.exists():
        return [f"FAIL  index-exists  {path.relative_to(REPO)} is missing"]
    if path.read_text() == render(index):
        return []
    served = {entry["name"]: entry for entry in json.loads(path.read_text()).get("skills", [])}
    tree = {entry["name"]: entry for entry in index["skills"]}
    failures = []
    for name in sorted(set(served) | set(tree)):
        if name not in served:
            failures.append(f"FAIL  index-current  {name} is in the tree but missing from {path.relative_to(REPO)}")
        elif name not in tree:
            failures.append(f"FAIL  index-current  {name} is in {path.relative_to(REPO)} but not in the tree")
        elif served[name] != tree[name]:
            failures.append(f"FAIL  index-current  {name} changed since {path.relative_to(REPO)} was written")
    return failures


def main():
    indexes = build()
    stray = [path for path in SKILLS.glob(f"*{INDEX}") if path.parent == SKILLS]

    if "--check" not in sys.argv[1:]:
        for plugin, index in indexes.items():
            (SKILLS / plugin / INDEX).write_text(render(index))
            print(f"wrote skills/{plugin}/{INDEX}: {len(index['skills'])} skills")
        for path in stray:
            path.unlink()
            print(f"removed {path.relative_to(REPO)}")
        return 0

    failures = [f"FAIL  index-flat  {path.relative_to(REPO)} is left from the flat layout" for path in stray]
    for plugin, index in indexes.items():
        failures += drift(SKILLS / plugin / INDEX, index)
    if failures:
        print("\n".join(failures))
        print("\nrun opencode/build-index.py to rewrite them")
        return 1
    total = sum(len(index["skills"]) for index in indexes.values())
    print(f"PASS  index-current  {total} skills match {len(indexes)} plugin indexes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
