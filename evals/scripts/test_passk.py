import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from passk import pass_at_k, pass_hat_k, summarize, table, trial_passed


class PassAtK(unittest.TestCase):
    def test_all_pass(self):
        self.assertEqual(pass_at_k(5, 5, 3), 1.0)

    def test_none_pass(self):
        self.assertEqual(pass_at_k(5, 0, 3), 0.0)

    def test_k1_is_the_pass_rate(self):
        self.assertAlmostEqual(pass_at_k(10, 3, 1), 0.3)

    def test_unbiased_estimate(self):
        self.assertAlmostEqual(pass_at_k(4, 1, 2), 0.5)

    def test_failures_fewer_than_k_means_certain(self):
        self.assertEqual(pass_at_k(4, 3, 2), 1.0)

    def test_k_above_n_is_undefined(self):
        self.assertIsNone(pass_at_k(2, 1, 3))


class PassHatK(unittest.TestCase):
    def test_all_pass(self):
        self.assertEqual(pass_hat_k(5, 5, 3), 1.0)

    def test_one_failure_in_two_trials(self):
        self.assertEqual(pass_hat_k(2, 1, 2), 0.0)

    def test_k1_is_the_pass_rate(self):
        self.assertAlmostEqual(pass_hat_k(10, 7, 1), 0.7)

    def test_unbiased_estimate(self):
        self.assertAlmostEqual(pass_hat_k(4, 3, 2), 0.5)

    def test_k_above_n_is_undefined(self):
        self.assertIsNone(pass_hat_k(2, 2, 3))


class Summarize(unittest.TestCase):
    def test_averages_over_tasks(self):
        trials = {"a": [True, True], "b": [True, False]}
        out = summarize(trials, [1, 2])
        self.assertAlmostEqual(out[1]["pass@k"], 0.75)
        self.assertAlmostEqual(out[2]["pass@k"], 1.0)
        self.assertAlmostEqual(out[2]["pass^k"], 0.5)
        self.assertEqual(out[2]["tasks"], 2)

    def test_skips_tasks_with_too_few_trials(self):
        trials = {"a": [True, True, True], "b": [False]}
        out = summarize(trials, [3])
        self.assertEqual(out[3]["tasks"], 1)
        self.assertEqual(out[3]["pass^k"], 1.0)

    def test_no_task_has_enough_trials(self):
        out = summarize({"a": [True]}, [2])
        self.assertIsNone(out[2]["pass@k"])
        self.assertEqual(out[2]["tasks"], 0)

    def test_table_lists_each_k(self):
        text = table({"a": [True, False, True]}, [1, 3])
        self.assertIn("k=1", text)
        self.assertIn("k=3", text)
        self.assertIn("0.667", text)


class TrialPassed(unittest.TestCase):
    def test_every_grader_must_pass(self):
        self.assertTrue(trial_passed([{"name": "a", "passed": True}, {"name": "b", "passed": True}]))
        self.assertFalse(trial_passed([{"name": "a", "passed": True}, {"name": "b", "passed": False}]))

    def test_skill_fired_is_an_indicator_not_a_grade(self):
        self.assertTrue(trial_passed([{"name": "a", "passed": True}, {"name": "skill-fired", "passed": False}]))

    def test_no_graders_is_not_a_pass(self):
        self.assertFalse(trial_passed([]))


if __name__ == "__main__":
    unittest.main()
