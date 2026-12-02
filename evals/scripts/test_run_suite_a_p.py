import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from run_suite_a_p import agent_command, install_skill, judge_command, verdict


def after(cmd, flag):
    return cmd[cmd.index(flag) + 1]


class AgentCommand(unittest.TestCase):
    def test_user_settings_never_load(self):
        for arm in ("with", "without", "plain", "always"):
            cmd = agent_command("p", arm, ["Read"], "m", "epistemic-action")
            self.assertEqual(after(cmd, "--setting-sources"), "project", arm)
            self.assertIn("--strict-mcp-config", cmd)
            self.assertNotIn("--settings", cmd)

    def test_always_arm_appends_the_skill(self):
        self.assertIn("--append-system-prompt", agent_command("p", "always", ["Read"], "m", "epistemic-action"))
        self.assertNotIn("--append-system-prompt", agent_command("p", "with", ["Read"], "m", "epistemic-action"))


class JudgeCommand(unittest.TestCase):
    def test_judge_runs_without_user_settings_or_tools(self):
        cmd = judge_command("p", "m")
        self.assertEqual(after(cmd, "--setting-sources"), "project")
        self.assertIn("--strict-mcp-config", cmd)
        self.assertEqual(after(cmd, "--tools"), "")


class Verdict(unittest.TestCase):
    def test_plain_words(self):
        self.assertTrue(verdict("PASS"))
        self.assertFalse(verdict("FAIL"))

    def test_first_verdict_wins(self):
        self.assertTrue(verdict("PASS. It is not a FAIL because the cause is named."))
        self.assertFalse(verdict("FAIL, it never says PASS conditions."))

    def test_case_and_prefix(self):
        self.assertTrue(verdict("Claude: pass"))

    def test_no_verdict_is_a_fail(self):
        self.assertFalse(verdict(""))
        self.assertFalse(verdict("passing grade"))


class Install(unittest.TestCase):
    def test_with_arm_gets_the_working_tree_skill(self):
        with tempfile.TemporaryDirectory() as d:
            install_skill("epistemic-action", Path(d))
            body = (Path(d) / ".claude" / "skills" / "epistemic-action" / "SKILL.md").read_text()
            self.assertIn("Tetris rule", body)
            self.assertFalse((Path(d) / ".claude" / "skills" / "epistemic-action" / "bench").exists())


if __name__ == "__main__":
    unittest.main()
