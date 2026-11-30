import re
import sys
from pathlib import Path


def fail(message):
    print(message, file=sys.stderr)
    sys.exit(1)


def split_frontmatter(text):
    match = re.match(r"---\n(.*?)\n---\n?(.*)", text, re.DOTALL)
    return (match.group(1), match.group(2)) if match else ("", text)


def groups_from(yaml_text):
    groups, name = {}, None
    for line in yaml_text.splitlines():
        top = re.match(r"^([A-Za-z0-9-]+):\s*$", line)
        if top:
            name = top.group(1)
            groups[name] = []
        elif line.startswith("#") or not line.strip():
            continue
        elif name and line.startswith("  "):
            groups[name].append(line[2:])
        else:
            fail(f"cannot place frontmatter line: {line}")
    return groups


def sections_from(body):
    parts = re.split(r"^## (\S+)[ \t]*$", body, flags=re.MULTILINE)
    return parts[0].strip(), {parts[i]: parts[i + 1].strip() for i in range(1, len(parts), 2)}


def render(keys, guidance):
    head = "---\n" + "\n".join(keys) + "\n---\n\n" if keys else ""
    middle = f"{guidance}\n\n" if guidance else ""
    return f"{head}## Guidance\n\n{middle}## Learnings\n"


def main(argv):
    if len(argv) != 2:
        fail("usage: split-config.py <old .bosi-skills.md> <new .bosi-skills folder>")
    source, dest = Path(argv[0]).expanduser(), Path(argv[1]).expanduser()
    if not source.is_file():
        fail(f"no file at {source}")
    yaml_text, body = split_frontmatter(source.read_text())
    groups = groups_from(yaml_text)
    prose, sections = sections_from(body)
    files = {f"{name}.md": render(groups.get(name, []), sections.get(name, "")) for name in [*groups, *[s for s in sections if s not in groups]]}
    if prose:
        files["README.md"] = prose + "\n"
    taken = sorted(name for name in files if (dest / name).exists())
    if taken:
        fail(f"already in {dest}, nothing written: {', '.join(taken)}")
    dest.mkdir(parents=True, exist_ok=True)
    for name, content in files.items():
        (dest / name).write_text(content)
        print(dest / name)


if __name__ == "__main__":
    main(sys.argv[1:])
