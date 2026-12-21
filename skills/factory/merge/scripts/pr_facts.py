#!/usr/bin/env python3
"""Collect gate evidence for one PR. Never approve, write or merge."""
import argparse
import json
import re
import subprocess

QUERY = '''
query($owner: String!, $repo: String!, $number: Int!, $cursor: String) {
  repository(owner: $owner, name: $repo) {
    pullRequest(number: $number) {
      state headRefOid reviewDecision
      reviewThreads(first: 100, after: $cursor) {
        nodes { id isResolved path line }
        pageInfo { hasNextPage endCursor }
      }
    }
  }
}'''


def gh(*args):
    return json.loads(subprocess.check_output(['gh', *args], text=True, timeout=60))


def facts(url, auto):
    match = re.fullmatch(r'https://github\.com/([\w.-]+)/([\w.-]+)/pull/(\d+)/?', url)
    if not match:
        raise ValueError('unsupported PR URL')
    owner, repo, number = match.groups()
    params = ['api', 'graphql', '--hostname', 'github.com', '-f', 'query=' + QUERY, '-f', 'owner=' + owner,
              '-f', 'repo=' + repo, '-F', 'number=' + number]
    threads = []
    cursors = set()
    cursor = []
    snapshot = None
    while True:
        page = gh(*params, *cursor)
        if page.get('errors'):
            raise ValueError('incomplete response')
        pr = page['data']['repository']['pullRequest']
        state, head, decision = pr['state'], pr['headRefOid'], pr['reviewDecision']
        if state in ('MERGED', 'CLOSED'):
            return {'state': state}
        if state != 'OPEN' or not head or decision not in (None, 'APPROVED', 'CHANGES_REQUESTED', 'REVIEW_REQUIRED'):
            raise ValueError('unknown PR state')
        if snapshot and snapshot != (head, decision):
            raise ValueError('PR changed while reading threads')
        snapshot = (head, decision)
        connection = pr['reviewThreads']
        for node in connection['nodes']:
            if not isinstance(node['isResolved'], bool):
                raise ValueError('unknown thread state')
            if not node['isResolved']:
                threads.append({'id': node['id'], 'path': node['path'], 'line': node['line']})
        info = connection['pageInfo']
        if info['hasNextPage'] is False:
            break
        after = info['endCursor']
        if not after or after in cursors:
            raise ValueError('missing or repeated thread cursor')
        cursors.add(after)
        cursor = ['-f', 'cursor=' + after]

    result = {'state': state, 'head': head, 'threads': threads, 'reviewDecision': decision}
    if auto and not threads:
        checks = gh('pr', 'checks', url, '--json', 'bucket,name')
        if not checks or any(check['bucket'] != 'pass' for check in checks):
            raise ValueError('checks not all passing')
        latest = gh('pr', 'view', url, '--json', 'state,headRefOid,reviewDecision')
        if (latest['state'], latest['headRefOid'], latest['reviewDecision']) != (state, head, decision):
            raise ValueError('PR changed while checking CI')
        result['passingChecks'] = len(checks)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pr')
    parser.add_argument('--auto', action='store_true')
    args = parser.parse_args()
    try:
        result = facts(args.pr, args.auto)
    except (KeyError, TypeError, ValueError, OSError, subprocess.SubprocessError):
        result = {'action': 'run'}
    print(json.dumps(result))


if __name__ == '__main__':
    main()
