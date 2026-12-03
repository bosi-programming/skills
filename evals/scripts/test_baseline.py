import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from baseline import summarize


def trial(root, skill, scenario, n, passed, cost, model="claude-opus-5-5", arm="with", error=None, touched=False):
    d = root / model / skill / scenario / arm / f"trial{n}"
    d.mkdir(parents=True)
    (d / "result.json").write_text(json.dumps({
        "skill": skill, "scenario": scenario, "arm": arm, "trial": n, "model": model,
        "error": error, "passed": passed, "touched_settings": touched, "cost": cost}))


class Summarize(unittest.TestCase):
    def test_counts_passes_and_mean_cost_per_scenario(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            trial(root, "code", "a", 1, True, 1.0)
            trial(root, "code", "a", 2, False, 3.0)
            out = summarize([root])
            self.assertEqual(out["claude-opus-5-5"]["code"]["a"]["with"], {"passed": 1, "trials": 2, "meanCost": 2.0})

    def test_drops_errors_and_settings_reads(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            trial(root, "code", "a", 1, True, 1.0)
            trial(root, "code", "a", 2, False, 1.0, error="timeout")
            trial(root, "code", "a", 3, False, 1.0, touched=True)
            self.assertEqual(summarize([root])["claude-opus-5-5"]["code"]["a"]["with"]["trials"], 1)

    def test_keeps_each_arm_apart(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            trial(root, "code", "a", 1, True, 1.0)
            trial(root, "code", "a", 1, False, 0.5, arm="without")
            out = summarize([root])["claude-opus-5-5"]["code"]["a"]
            self.assertEqual(out["with"]["passed"], 1)
            self.assertEqual(out["without"], {"passed": 0, "trials": 1, "meanCost": 0.5})

    def test_a_later_run_of_one_arm_keeps_the_other(self):
        with tempfile.TemporaryDirectory() as d:
            old, new = Path(d) / "old", Path(d) / "new"
            trial(old, "code", "a", 1, True, 1.0)
            trial(new, "code", "a", 1, False, 0.5, arm="without")
            out = summarize([old, new])["claude-opus-5-5"]["code"]["a"]
            self.assertEqual(set(out), {"with", "without"})

    def test_a_later_run_replaces_a_scenario_whole(self):
        with tempfile.TemporaryDirectory() as d:
            old, new = Path(d) / "old", Path(d) / "new"
            trial(old, "code", "a", 1, False, 1.0)
            trial(old, "code", "a", 2, False, 1.0)
            trial(old, "code", "b", 1, True, 1.0)
            trial(new, "code", "a", 1, True, 2.0)
            out = summarize([old, new])["claude-opus-5-5"]["code"]
            self.assertEqual(out["a"]["with"], {"passed": 1, "trials": 1, "meanCost": 2.0})
            self.assertEqual(out["b"]["with"]["passed"], 1)

    def test_only_scenarios_that_still_exist(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            trial(root, "code", "a", 1, True, 1.0)
            trial(root, "code", "gone", 1, True, 1.0)
            out = summarize([root], keep={("code", "a")})
            self.assertEqual(list(out["claude-opus-5-5"]["code"]), ["a"])


if __name__ == "__main__":
    unittest.main()
