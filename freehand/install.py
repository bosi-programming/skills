"""Expose marketplace skills to Freehand's one-level skill discovery."""

import argparse
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = 'bosi-programming-skills'


def targets(selection):
    catalog = json.loads((ROOT / '.claude-plugin/marketplace.json').read_text())
    plugins = {entry['name']: entry for entry in catalog['plugins']}
    links = {}
    visited = set()

    def include(name, chain):
        if name in chain:
            raise ValueError(f'Circular dependency: {" -> ".join((*chain, name))}')
        if name not in plugins:
            raise ValueError(f'Unknown plugin: {name}. Choose from: {", ".join(plugins)}')
        if name in visited:
            return
        plugin = plugins[name]
        for dependency in plugin.get('dependencies', []):
            include(dependency, (*chain, name))
        for path in plugin.get('skills', []):
            source = ROOT / path
            if source.parent != ROOT / 'skills' / name or not (source / 'SKILL.md').is_file():
                raise ValueError(f'Invalid skill in {name}: {path}')
            if source.name in links:
                raise ValueError(f'Duplicate Freehand skill: {source.name}')
            links[source.name] = str(source)
        visited.add(name)

    for name in selection:
        include(name, ())
    return links


def sync(args):
    home = Path(os.environ.get('FREEHAND_HOME') or Path.home() / '.freehand')
    skills = home / 'skills'
    receipt = home / f'{BUNDLE}.json'
    saved = json.loads(receipt.read_text()) if receipt.exists() else {}
    previous = saved.get('links', {})
    selection = args.plugins or (saved.get('plugins') if args.check else None) or [BUNDLE]
    wanted = {} if args.uninstall else targets(selection)
    remove, create = [], []

    # Plan the whole update before touching anything. A broken symlink still
    # belongs to us only if its literal target matches the installation receipt.
    for name in sorted(previous.keys() | wanted.keys()):
        if not name or Path(name).name != name or name == '..':
            raise ValueError(f'Invalid skill name: {name!r}')
        link = skills / name
        current = str(link.readlink()) if link.is_symlink() else None
        owned = current is not None and current == previous.get(name)
        if owned and current == wanted.get(name):
            continue
        if owned:
            remove.append(link)
        elif name in wanted and (current is not None or link.exists()):
            raise ValueError(f'Refusing to overwrite an unmanaged entry: {link}')
        if name in wanted:
            create.append(link)

    if args.check:
        if create or remove or previous != wanted:
            raise ValueError(f'Out of sync. Run: python3 freehand/install.py {" ".join(selection)}')
        print(f'Verified {len(wanted)} Freehand skills.')
        return

    if create:
        skills.mkdir(parents=True, exist_ok=True)
    for link in remove:
        link.unlink()
    for link in create:
        link.symlink_to(wanted[link.name], target_is_directory=True)
    state = {'plugins': selection, 'links': wanted}
    if args.uninstall:
        receipt.unlink(missing_ok=True)
    elif state != saved:
        home.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile('w', dir=home, delete=False) as tmp:
            json.dump(state, tmp, indent=2, sort_keys=True)
        Path(tmp.name).replace(receipt)
    print(f'Freehand: {len(create)} linked, {len(remove)} removed, {len(wanted)} managed.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plugins', nargs='*', help='Plugins to keep, plus dependencies (default: all)')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--check', action='store_true', help='Verify the selection without changes (default: last install)')
    mode.add_argument('--uninstall', action='store_true', help='Remove only links created by this installer')
    args = parser.parse_args()
    if args.uninstall and args.plugins:
        parser.error('--uninstall removes all managed links; omit plugin names')
    try:
        sync(args)
    except (OSError, ValueError) as exc:
        parser.exit(1, f'{exc}\n')


if __name__ == '__main__':
    main()
