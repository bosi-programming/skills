import subprocess
import unittest
from unittest.mock import patch

import pr_facts

URL = 'https://github.com/example/project/pull/23'
OPEN = {'state': 'OPEN', 'headRefOid': 'abc', 'reviewDecision': 'APPROVED'}


def page(threads=(), cursor=None, **fields):
    connection = {'nodes': list(threads), 'pageInfo': {'hasNextPage': bool(cursor), 'endCursor': cursor}}
    pr = {**OPEN, **fields, 'reviewThreads': connection}
    return {'data': {'repository': {'pullRequest': pr}}}


class PullRequestFacts(unittest.TestCase):
    def test_paginate_threads_before_checks(self):
        thread = {'id': '123', 'path': 'test.py', 'line': 9, 'isResolved': False}
        with patch.object(pr_facts, 'gh', side_effect=[page([{'isResolved': True}], 'next'), page([thread])]) as gh:
            result = pr_facts.facts(URL, True)
            self.assertIn('cursor=next', gh.call_args.args)
            self.assertEqual(result['threads'], [{'id': '123', 'path': 'test.py', 'line': 9}])
            self.assertNotIn('passingChecks', result)

    def test_manual_ignores_ci_and_closed_never_passes(self):
        for state in ['OPEN', 'MERGED', 'CLOSED']:
            with patch.object(pr_facts, 'gh', side_effect=[page(state=state)]) as gh:
                result = pr_facts.facts(URL, False)
                self.assertEqual(result['state'], state)
                self.assertNotIn('passingChecks', result)
                self.assertEqual(gh.call_count, 1)

    def test_green_checks_are_not_approval(self):
        requested = dict(OPEN, reviewDecision='CHANGES_REQUESTED')
        with patch.object(pr_facts, 'gh', side_effect=[page(**requested), [{'bucket': 'pass'}], requested]) as gh:
            result = pr_facts.facts(URL, True)
            self.assertEqual(result['passingChecks'], 1)
            self.assertEqual(result['reviewDecision'], 'CHANGES_REQUESTED')
            self.assertEqual([call.args[:2] for call in gh.call_args_list],
                             [('api', 'graphql'), ('pr', 'checks'), ('pr', 'view')])

    def test_incomplete_or_changed_evidence_uses_normal_stage(self):
        for replies in [[{'errors': ['partial']}], [page(), []], [page(), [{'bucket': 'pending'}]],
                        [page(), subprocess.CalledProcessError(1, 'gh')], [page(), [{'bucket': 'fail'}]],
                        [page(), [{'bucket': 'pass'}], dict(OPEN, headRefOid='new')],
                        [page(cursor='next'), page(cursor='next')], [page(cursor='next'), page(headRefOid='new')]]:
            with self.subTest(replies=replies), patch.object(pr_facts, 'gh', side_effect=replies), \
                    patch('sys.argv', ['pr_facts.py', URL, '--auto']), patch('builtins.print') as output:
                pr_facts.main()
                output.assert_called_once_with('{"action": "run"}')
