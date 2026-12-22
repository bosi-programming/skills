import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))

from compare_lines import LITE, NORMAL, summarize
from run_scenarios import run_one, usage_metrics


class Usage(unittest.TestCase):
    def test_counts_all_models_and_cache_once(self):
        metrics = usage_metrics({'modelUsage': {
            'driver': {'inputTokens': 5, 'outputTokens': 10, 'cacheReadInputTokens': 100},
            'worker': {'inputTokens': 20, 'outputTokens': 15, 'cacheCreationInputTokens': 7},
        }, 'usage': {'input_tokens': 25, 'output_tokens': 25}})
        self.assertEqual(metrics, {'tokens': 157, 'cache_read': 100, 'cache_write': 7})

    def test_last_turn_usage_is_not_a_session_total(self):
        usage = {'input_tokens': 3, 'output_tokens': 4, 'cache_read_input_tokens': 11}
        self.assertIsNone(usage_metrics({'usage': usage})['tokens'])

    def test_measures_the_process_not_the_last_result_duration(self):
        event = json.dumps({'type': 'result', 'duration_ms': 40, 'result': 'ok'})
        cli = subprocess.CompletedProcess([], 0, stdout=f'{event}\n{event}\n')
        item = {'skill': LITE, 'data': {'name': 'test', 'prompt': 'run', 'assertions': []}}
        with tempfile.TemporaryDirectory() as out, patch('run_scenarios.subprocess.run', return_value=cli), \
                patch('run_scenarios.time.monotonic', side_effect=[1.0, 5.5]):
            row, _ = run_one(item, 'without', 1, 'model', Path(out), 10)
        self.assertEqual(row['seconds'], 4.5)

    def test_missing_usage_is_not_a_free_run(self):
        self.assertIsNone(usage_metrics({})['tokens'])


def result(skill, trial=1, tokens=20, **fields):
    return {'skill': skill, 'trial': trial, 'tokens': tokens, 'scenario': 'plan',
            'model': 'm', 'passed': True, 'tools': [], 'arm': 'with', **fields}


class Comparison(unittest.TestCase):
    def test_excludes_incomplete_dirty_and_mismatched_pairs(self):
        rows = [result(NORMAL), result(LITE, tokens=10),
                result(NORMAL, 2), result(LITE, 2, error='timeout'),
                result(NORMAL, 3), result(LITE, 3, touched_settings=True),
                result(NORMAL, 4), result(LITE, 4, model='other'),
                result(NORMAL, 5), result(LITE, 5, scenario='other'),
                result(NORMAL, 6), result(LITE, 6, tokens=None)]
        summary = summarize(rows)
        self.assertEqual(summary['pairs'], 1)
        self.assertEqual(summary['savings'], 50)

    def test_failures_count_but_do_not_make_a_failed_shortcut_look_cheaper(self):
        summary = summarize([result(NORMAL), result(LITE, tokens=1, passed=False)])
        self.assertEqual(summary[LITE]['passed'], 0)
        self.assertIsNone(summary['savings'])

    def test_lite_delegating_is_a_failure(self):
        summary = summarize([result(NORMAL), result(LITE, tools=['Agent'])])
        self.assertEqual(summary[LITE]['passed'], 0)
