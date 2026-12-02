import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from judge_labels import rates, sample, split


def item(i, judge, grader="g"):
    return {"id": f"x{i}", "grader": grader, "judge_passed": judge}


class Sample(unittest.TestCase):
    def test_takes_every_judge_fail_when_they_are_scarce(self):
        pool = [item(i, i < 5) for i in range(5)] + [item(i, False) for i in range(5, 8)]
        pool += [item(i, True) for i in range(8, 40)]
        got = sample(pool, 20, seed=1)
        self.assertEqual(len(got), 20)
        self.assertEqual(sum(1 for x in got if not x["judge_passed"]), 3)

    def test_balances_when_both_are_plentiful(self):
        pool = [item(i, i % 2 == 0) for i in range(200)]
        got = sample(pool, 100, seed=1)
        self.assertEqual(sum(1 for x in got if x["judge_passed"]), 50)

    def test_spreads_passes_across_graders(self):
        pool = [item(i, True, "a") for i in range(50)] + [item(i, True, "b") for i in range(50, 100)]
        got = sample(pool, 20, seed=1)
        self.assertEqual(sum(1 for x in got if x["grader"] == "a"), 10)

    def test_is_deterministic(self):
        pool = [item(i, i % 3 == 0) for i in range(90)]
        self.assertEqual(sample(pool, 30, seed=7), sample(pool, 30, seed=7))


class Split(unittest.TestCase):
    def test_disjoint_and_complete(self):
        labeled = [dict(item(i, True), human=i % 2 == 0) for i in range(100)]
        s = split(labeled, seed=42)
        ids = [x["id"] for part in s.values() for x in part]
        self.assertEqual(sorted(ids), sorted(x["id"] for x in labeled))
        self.assertEqual(len(set(ids)), 100)

    def test_sizes_and_stratified(self):
        labeled = [dict(item(i, True), human=i % 2 == 0) for i in range(100)]
        s = split(labeled, seed=42)
        self.assertEqual(len(s["train"]), 16)
        self.assertEqual(len(s["test"]), 40)
        self.assertEqual(sum(1 for x in s["test"] if x["human"]), 20)


class Rates(unittest.TestCase):
    def test_tpr_and_tnr(self):
        rows = [
            {"human": True, "judge_passed": True},
            {"human": True, "judge_passed": False},
            {"human": False, "judge_passed": False},
            {"human": False, "judge_passed": False},
        ]
        r = rates(rows)
        self.assertEqual(r["tpr"], 0.5)
        self.assertEqual(r["tnr"], 1.0)
        self.assertEqual(r["n_pass"], 2)
        self.assertEqual(r["n_fail"], 2)

    def test_no_human_fails_gives_no_tnr(self):
        self.assertIsNone(rates([{"human": True, "judge_passed": True}])["tnr"])


if __name__ == "__main__":
    unittest.main()
