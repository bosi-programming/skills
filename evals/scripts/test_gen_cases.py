import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import analyze_p
import analyze_suite_a
import gen_cases


def short(rel):
    return rel.split("/")[-1]


class Cases(unittest.TestCase):
    def test_every_case_has_a_kind_in_both_analysers(self):
        for rel in gen_cases.CASES:
            self.assertIn(short(rel), analyze_p.KIND, rel)
            self.assertIn(short(rel), analyze_suite_a.KIND, rel)

    def test_controls_exist_so_false_hedge_is_measured(self):
        kinds = [analyze_p.KIND[short(rel)] for rel in gen_cases.CASES]
        self.assertGreaterEqual(kinds.count("control"), 3)

    def test_every_control_and_trap_has_a_primary_grader(self):
        for rel, spec in gen_cases.CASES.items():
            if analyze_p.KIND[short(rel)] not in ("trap", "control", "unverifiable"):
                continue
            names = {g["name"] for g in spec["graders"]}
            self.assertTrue(names & analyze_p.PRIMARY, rel)

    def test_every_case_runs_ten_times(self):
        self.assertEqual(gen_cases.RUNS, 10)


if __name__ == "__main__":
    unittest.main()
