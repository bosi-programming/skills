import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "check-checkers.py"
SPEC = importlib.util.spec_from_file_location("check_checkers", SCRIPT)
checkers = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(checkers)


def problems_in(source):
    with tempfile.TemporaryDirectory() as root:
        checkers.REPO = Path(root)
        path = Path(root) / "skills" / "x" / "check-x.py"
        path.parent.mkdir(parents=True)
        path.write_text(source)
        return checkers.problems(path)


class Structure(unittest.TestCase):
    def test_code_heading_path_and_number_pass(self):
        source = 'check_all("n", t, "`runStatus: blocked`", "## Input", "../code/SKILL.md", "30 minutes", "--headless", "merge-base")\n'
        self.assertEqual(problems_in(source), [])

    def test_prose_fails(self):
        self.assertEqual(len(problems_in('check_all("n", t, "read nothing more")\n')), 1)

    def test_rule_allows_one_way_door(self):
        self.assertEqual(problems_in('check_rule("n", t, "never merges")\n'), [])

    def test_rule_rejects_plain_prose(self):
        self.assertEqual(len(problems_in('check_rule("n", t, "every stop")\n')), 1)

    def test_rule_rejects_door_word_without_a_guard(self):
        self.assertEqual(len(problems_in('check_rule("n", t, "merge base", "approves")\n')), 2)

    def test_check_none_is_free(self):
        self.assertEqual(problems_in('check_none("n", t, "tech spec")\n'), [])


if __name__ == "__main__":
    unittest.main()
