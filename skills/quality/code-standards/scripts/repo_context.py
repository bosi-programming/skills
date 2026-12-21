#!/usr/bin/env python3
"""Share compact, configuration-bound discovery facts within one run."""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

STANDARDS = {'AGENTS.md', 'CLAUDE.md', 'README.md', 'CODING_STANDARDS.md', 'CONTRIBUTING.md', 'TESTING.md'}
MANAGERS = {'package-lock.json': 'npm', 'pnpm-lock.yaml': 'pnpm', 'yarn.lock': 'yarn',
            'bun.lock': 'bun', 'bun.lockb': 'bun', 'uv.lock': 'uv', 'poetry.lock': 'poetry'}
CONFIGS = {
    'package.json', 'pnpm-workspace.yaml', 'pyproject.toml', 'setup.cfg', 'tox.ini', 'pytest.ini',
    'requirements.txt', 'ruff.toml', '.ruff.toml', 'mypy.ini', '.editorconfig', 'biome.json',
    'biome.jsonc', 'deno.json', 'deno.jsonc', 'go.mod', 'go.sum', 'Cargo.toml', 'Cargo.lock',
    'Gemfile', 'Gemfile.lock', 'pom.xml', 'build.gradle', 'build.gradle.kts', 'Makefile',
}
PREFIXES = ('eslint.config.', '.eslintrc', '.prettierrc', 'prettier.config.', 'tsconfig.',
            'jest.config.', 'vitest.config.', 'vite.config.', 'playwright.config.')
TEST_DIRS = ('tests', 'test', '__tests__', 'spec', 'src/test')


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def signature(root, scope):
    """Hash actual files, not HEAD: include uncommitted edits and newly added inputs."""
    files = []
    directory = scope
    while True:
        for path in sorted(directory.iterdir()):
            name = path.name
            if not (name in STANDARDS or name in MANAGERS or name in CONFIGS or name.startswith(PREFIXES)):
                continue
            if path.is_symlink() or not path.is_file():
                raise ValueError('unsupported configuration')
            with path.open('rb') as stream:
                checksum = hashlib.sha256()
                for block in iter(lambda: stream.read(65536), b''):
                    checksum.update(block)
            files.append((str(path.relative_to(root)), checksum.hexdigest()))
        if directory == root:
            break
        directory = directory.parent
    tests = [name for name in TEST_DIRS if (scope / name).is_dir()]
    stamp = digest(json.dumps([1, str(root), str(scope), files, tests]))[:24]
    return stamp, [path for path, _ in files], tests


def discover(root, files, tests):
    facts = {'standards': [], 'config': [], 'testDirs': tests}
    package = None
    for path in files:  # nearest package first
        name = Path(path).name
        facts['standards' if name in STANDARDS else 'config'].append(path)
        if name in MANAGERS:
            facts.setdefault('managers', []).append(MANAGERS[name])
        if name == 'package.json' and package is None:
            package = json.loads((root / path).read_text())
            manager = package.get('packageManager', '').split('@')[0]
            if manager in ('npm', 'pnpm', 'yarn', 'bun'):
                facts['packageManager'] = manager
            scripts = package.get('scripts', {})
            facts['scripts'] = [key for key in ('test', 'lint', 'typecheck', 'type-check', 'check') if key in scripts]
            facts['runnerHints'] = [key for key in ('vitest', 'jest', 'mocha', '@playwright/test')
                                    if key in package.get('devDependencies', {}) or key in package.get('dependencies', {})]
    return {key: value for key, value in facts.items() if value}


def validate(notes):
    if not isinstance(notes, dict) or len(json.dumps(notes)) > 2048:
        raise ValueError('expected compact facts')
    if notes.keys() - {'language', 'runner', 'testLayout', 'rules', 'checks'}:
        raise ValueError('unknown field')
    rules = notes.get('rules', [])
    checks = notes.get('checks', {})
    if not isinstance(rules, list) or not isinstance(checks, dict) or checks.keys() - {'test', 'lint', 'typecheck'}:
        raise ValueError('invalid rules or checks')
    values = [notes[k] for k in ('language', 'runner', 'testLayout') if k in notes]
    for value in [*values, *rules, *checks.values()]:
        if not isinstance(value, str) or not value.strip() or not value.isprintable():
            raise ValueError('expected single-line text')


def save(path, data):
    handle, temp = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(handle, 'w') as stream:
            json.dump(data, stream)
        os.replace(temp, path)
    finally:
        Path(temp).unlink(missing_ok=True)


def context(folder, remember, notes):
    import fcntl

    root = Path(subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], text=True,
                                        stderr=subprocess.DEVNULL).strip()).resolve()
    scope = Path.cwd()
    if not scope.is_relative_to(root) or folder.is_relative_to(root):
        raise ValueError('use an external run directory')
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    key = digest(str(scope))[:24]
    path = folder / (key + '.json')
    # A test writer and a code writer can start together. Merge only the
    # keys each learned, and never publish observations for an older stamp.
    with (folder / (key + '.lock')).open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        stamp, files, tests = signature(root, scope)
        if remember is not None and remember != stamp:
            return {'status': 'stale'}
        try:
            data = json.loads(path.read_text())
            if data['stamp'] != stamp or not isinstance(data['facts'], dict):
                raise ValueError('out of date')
            validate(data['verified'])
        except (FileNotFoundError, ValueError, TypeError, KeyError):
            data = {'stamp': stamp, 'facts': discover(root, files, tests), 'verified': {}}
        else:
            if remember is None:
                return data
        if remember is not None:
            validate(notes)
            verified = data['verified']
            if 'checks' in notes:
                notes['checks'] = {**verified.get('checks', {}), **notes['checks']}
            verified.update(notes)
            validate(verified)
        save(path, data)
        return data if remember is None else {'status': 'saved'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path, help='private scratch directory for this run')
    parser.add_argument('--remember', metavar='STAMP', help='merge verified facts from JSON on stdin')
    args = parser.parse_args()
    try:
        notes = json.load(sys.stdin) if args.remember is not None else None
        result = context(args.folder.resolve(), args.remember, notes)
    except (ImportError, OSError, subprocess.CalledProcessError, ValueError, TypeError, AttributeError):
        result = {'status': 'discover'}
    print(json.dumps(result, separators=(',', ':')))


if __name__ == '__main__':
    main()
