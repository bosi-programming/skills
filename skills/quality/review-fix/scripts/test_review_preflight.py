import unittest

from preflight import dispatch

HEAD = 'deadbeef' * 5
CLEAN = '''Reviewed: deadbeef on main
Totals: Spec 0, Standards 0, Tests 0
Not verified: lint unavailable
Not verified: CI pending'''


class ReviewPreflight(unittest.TestCase):
    def test_clean_preserves_all_gaps(self):
        self.assertEqual(dispatch(CLEAN, HEAD), {
            'action': 'inline',
            'log': ['Reviewed: deadbeef on main', 'Not verified: lint unavailable', 'Not verified: CI pending'],
        })

    def test_stale_incomplete_or_nonempty(self):
        for report in ['review not run: bad ref', CLEAN.replace('deadbeef', 'abcdef01'),
                       CLEAN.split('Not verified')[0], 'Tests · hard · a:1\n' + CLEAN,
                       CLEAN + '\nunexpected', *(CLEAN.replace(axis + ' 0', axis + ' 1')
                                                  for axis in ['Spec', 'Standards', 'Tests'])]:
            with self.subTest(report=report):
                self.assertEqual(dispatch(report, HEAD)['action'], 'run')
