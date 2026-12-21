#!/usr/bin/env python3
"""Choose reviewer isolation, never which checks or findings to keep."""
import re
import subprocess
import sys
from pathlib import PurePosixPath

MAX_FILES = 4
MAX_LINES = 120
SENSITIVE = re.compile(
    r'auth|login|logout|session|password|secret|credential|token|permission|access.?control|'
    r'privilege|security|crypto|encrypt|decrypt|cookie|payment|billing|migration|schema|'
    r'public.?api|openapi|contract|webhook|deserialize|sanitiz|eval\(|subprocess|\bexec\(',
    re.I,
)
INFRA = re.compile(
    r'(^|/)(\.github|\.gitlab|\.env|dockerfile|terraform|infra|deploy|package\.json|'
    r'pyproject\.toml|requirements|go\.mod|go\.sum|cargo\.toml|gemfile|pom\.xml|composer\.json)'
    r'|(?:^|[-./])lock(\.|$)|\.(sql|proto|graphql|tf|ya?ml)$', re.I,
)


def git(*args):
    return subprocess.check_output(['git', *args], stderr=subprocess.DEVNULL).decode('utf-8')


def layout(fixed_point):
    base = git('rev-parse', '--verify', '--end-of-options', fixed_point + '^{commit}').strip()
    head = git('rev-parse', '--verify', 'HEAD').strip()
    diff = ['--no-ext-diff', '--no-textconv', '--no-renames', '--ignore-submodules=none',
            '--no-color', '--no-relative', f'{base}...{head}', '--']
    stats = git('diff', '--numstat', '-z', *diff).rstrip('\0').split('\0')
    if not stats[0] or len(stats) > MAX_FILES:
        return 'full'
    total = 0
    folders = set()
    for entry in stats:
        added, deleted, path = entry.split('\t', 2)
        if not added.isdecimal() or not deleted.isdecimal():  # binary
            return 'full'
        total += int(added) + int(deleted)
        folders.add(PurePosixPath(path).parent)
        if len(folders) > 1 or total > MAX_LINES or INFRA.search(path) or SENSITIVE.search(path):
            return 'full'
    patch = git('diff', '--unified=0', *diff)
    if not total or not patch or len(patch) > 32768 or SENSITIVE.search(patch):
        return 'full'
    if re.search(r'^(old mode |new mode |.* mode (120000|160000)|Submodule |[+-]Subproject commit )', patch, re.M):
        return 'full'
    return 'compact'


if __name__ == '__main__':
    try:
        print(layout(sys.argv[1]) if len(sys.argv) == 2 else 'full')
    except (OSError, ValueError, subprocess.CalledProcessError):
        print('full')
