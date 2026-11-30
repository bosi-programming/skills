import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "traffic.py"
SPEC = importlib.util.spec_from_file_location("traffic", SCRIPT)
traffic = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(traffic)

HEADER = "date,clones,unique_cloners,views,unique_visitors\n"


def day(date, count, uniques):
    return {"timestamp": f"{date}T00:00:00Z", "count": count, "uniques": uniques}


class Merge(unittest.TestCase):
    def test_empty_history_takes_every_day(self):
        csv = traffic.merge("", {"clones": [day("2026-11-29", 26, 8)]}, {"views": [day("2026-11-29", 1, 1)]})
        self.assertEqual(csv, HEADER + "2026-11-29,26,8,1,1\n")

    def test_a_day_with_clones_and_no_views_records_zero_views(self):
        csv = traffic.merge("", {"clones": [day("2026-11-27", 78, 19)]}, {"views": []})
        self.assertEqual(csv, HEADER + "2026-11-27,78,19,0,0\n")

    def test_new_numbers_replace_a_recorded_day(self):
        history = HEADER + "2026-11-29,3,2,0,0\n"
        csv = traffic.merge(history, {"clones": [day("2026-11-29", 26, 8)]}, {"views": []})
        self.assertEqual(csv, HEADER + "2026-11-29,26,8,0,0\n")

    def test_days_gone_from_the_api_stay_recorded(self):
        history = HEADER + "2026-11-01,5,2,1,1\n"
        csv = traffic.merge(history, {"clones": [day("2026-11-29", 26, 8)]}, {"views": []})
        self.assertEqual(csv, HEADER + "2026-11-01,5,2,1,1\n2026-11-29,26,8,0,0\n")

    def test_rows_stay_in_date_order(self):
        history = HEADER + "2026-11-29,26,8,0,0\n"
        csv = traffic.merge(history, {"clones": [day("2026-11-16", 9, 3)]}, {"views": []})
        self.assertEqual(csv, HEADER + "2026-11-16,9,3,0,0\n2026-11-29,26,8,0,0\n")


if __name__ == "__main__":
    unittest.main()
