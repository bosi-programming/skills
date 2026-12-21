#!/usr/bin/env python3
"""Only a complete, clean headless report for this commit can skip the fixer."""
import json
import re
import subprocess
import sys
from pathlib import Path


def dispatch(report, head):
    lines = report.strip().splitlines()
    if len(lines) < 3 or lines[1] != 'Totals: Spec 0, Standards 0, Tests 0':
        return {'action': 'run'}
    reviewed = re.fullmatch(r'Reviewed: ([a-f0-9]{7,64}) on \S+', lines[0])
    if not reviewed or not head.startswith(reviewed[1]):
        return {'action': 'run'}
    if not all(re.fullmatch(r'Not verified: \S.*', line) for line in lines[2:]):
        return {'action': 'run'}
    return {'action': 'inline', 'log': [lines[0], *lines[2:]]}


if __name__ == '__main__':
    try:
        sha = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
        result = dispatch(Path(sys.argv[1]).read_text(), sha)
    except (OSError, UnicodeError, subprocess.CalledProcessError):
        result = {'action': 'run'}
    print(json.dumps(result))
