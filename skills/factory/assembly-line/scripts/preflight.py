#!/usr/bin/env python3
"""Read-only stage dispatch. Only a positive inline result replaces a worker."""
import argparse
import json
import re
import subprocess
from pathlib import Path

import card

RUN = {"action": "run"}


def read_card(path):
    lines = card.load(path)
    end = card.frontmatter_end(lines)
    if not end or not any(line.startswith('task:') for line in lines[1:end]):
        raise ValueError('not a work card')
    lines_front = lines[1:end]
    body = re.sub(r'<!--.*?-->', '', '\n'.join(lines[end + 1:]), flags=re.S)
    if '<!--' in body:
        raise ValueError('unfinished comment')
    lines = body.splitlines()
    result = {}
    for name, start, stop in card.sections(lines):
        if name in result:
            raise ValueError('duplicate heading')
        result[name] = '\n'.join(lines[start + 1:stop]).strip()
    return lines_front, result


def follow_ups(parts):
    # Preserve earlier fixes only on an exact match of the stage's 80-character ref.
    previous = parts.get('Follow-ups', '').splitlines()
    fixed = []
    for line in parts['Quality Gate Results'].splitlines():
        bullet = re.match(r'\s*[-+*]\s+(.+)', line)
        if not bullet:
            continue
        text = bullet[1].replace('**', '').replace('`', '').strip().lower()
        if text.startswith(('not verified:', 'reviewed:', 'passed ', 'lint ')):
            continue
        if re.fullmatch(r'(judgement call|scope creep)\s*(?::|—)?\s*none\.?', text):
            continue
        if text.startswith('judgement call') and re.search(r' — (?:kept|left as is)\.?$', text):
            continue
        if text.startswith(('judgement call', 'scope creep')) or re.search(
            r'(?:^|\s+—\s+)(medium|low|moderate|minor)(?:\s+—\s+|$)', text
        ):
            ref = bullet[1][:80].strip()
            matches = [old for old in previous if old.startswith(f'- quality-gate {ref} — fixed — ')]
            if len(matches) != 1 or not matches[0].split(' — fixed — ')[-1].strip():
                return RUN
            if matches[0] not in fixed:
                fixed.append(matches[0])

    ignored = []
    for entry in re.split(r'(?m)^-\s+', parts['Open Questions']):
        if not entry.strip():
            continue
        question = re.match(r'(\S+) — ([^:\n]+):', entry)
        if not question:
            return RUN
        _, marker, answer = entry.rpartition('answer:')
        if question[2] == 'follow-ups' or (marker and answer.strip()):
            continue
        ref = 'open-question ' + question[1]
        if ref not in ignored:
            ignored.append(ref)
    if re.search(r'(?m)^\s*(?:[-*+]\s+)?unattended:(?!\s*follow-ups)', parts['Decisions']):
        ignored.append('unattended decisions')
    return {'action': 'inline', 'ignored': ignored, 'fixed': fixed}


def git(*args):
    return subprocess.check_output(['git', *args], stderr=subprocess.DEVNULL, text=True).rstrip('\n')


def non_source(path):
    # Narrow candidates only. The driver confirms these are tests or prose
    # in this project before taking the shortcut.
    name = Path(path).name
    return (name.endswith(('.md', '.rst')) or
            bool(re.fullmatch(r'(?:test_.+|.+_test)\.py|.+_test\.go|.+\.(?:spec|test)\.[jt]sx?', name)))


def refactor(parts, base):
    prior = parts.get('Refactor', '')
    if prior:
        saved = re.findall(r'(?m)^(?:- )?refactor-base:\s*([a-f0-9]{7,64})\s*$', prior)
        if len(saved) != 1:
            return RUN
        base = saved[0]
    head = git('rev-parse', 'HEAD')
    if not base:
        base = git('merge-base', 'HEAD', 'origin/HEAD')
    if not re.fullmatch(r'[a-f0-9]{7,64}', base):
        return RUN
    base = git('rev-parse', '--verify', base + '^{commit}')
    if not prior and head == base:
        return RUN  # A first run on the default branch needs the real before-work SHA.
    git('merge-base', '--is-ancestor', base, head)
    if git('status', '--porcelain', '--untracked-files=all'):
        return RUN
    paths = git('diff', '--name-only', '-z', '--no-renames', base, head).split('\0')
    paths = [path for path in paths if path]
    if not all(map(non_source, paths)):
        return RUN
    return {'action': 'inline', 'head': head, 'paths': paths}


def code_docs(front, parts):
    if not any(re.match(r'^phasesCompleted:\s*\[.*\b(?:prepare-pr|plating)\b.*\]', line) for line in front):
        return RUN
    if not all(key in parts for key in ('PR', 'Problem', 'Solution')):
        return RUN
    for root in (Path.cwd(), Path.home()):
        try:
            lines = (root / '.bosi-skills/feature-recipe.md').read_text().splitlines()
        except FileNotFoundError:
            continue
        if not lines or lines[0] != '---':
            continue
        end = card.frontmatter_end(lines)
        if not end:
            return RUN
        keys = [line for line in lines[1:end] if 'docsDestination' in line and not line.lstrip().startswith('#')]
        if keys:
            if len(keys) == 1 and re.fullmatch(r'''docsDestination:\s*(?:none|'none'|"none")(?:\s+#.*)?\s*''', keys[0]):
                return {'action': 'inline', 'reason': 'docsDestination none'}
            return RUN
    return RUN


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=['refactor', 'follow-ups', 'code-docs'])
    parser.add_argument('card')
    parser.add_argument('--base', help='known before-work commit if no saved refactor-base')
    args = parser.parse_args()
    try:
        front, parts = read_card(args.card)
        if args.stage == 'refactor':
            result = refactor(parts, args.base)
        elif args.stage == 'code-docs':
            result = code_docs(front, parts)
        else:
            result = follow_ups(parts)
    except (card.Fatal, KeyError, ValueError, OSError, subprocess.CalledProcessError):
        result = RUN
    print(json.dumps(result))


if __name__ == '__main__':
    main()
