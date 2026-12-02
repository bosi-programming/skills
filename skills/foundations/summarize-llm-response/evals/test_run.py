import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from run import command


class Command(unittest.TestCase):
    def test_user_settings_never_load(self):
        cmd = command("p", "m", "without")
        i = cmd.index("--setting-sources")
        self.assertEqual(cmd[i + 1], "project")

    def test_with_arm_appends_the_skill(self):
        self.assertIn("--append-system-prompt", command("p", "m", "with"))
        self.assertNotIn("--append-system-prompt", command("p", "m", "without"))


if __name__ == "__main__":
    unittest.main()
