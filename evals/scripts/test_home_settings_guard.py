import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from run_scenarios import guard_home_settings

GUARD = Path(__file__).with_name("home_settings_guard.py")


REPO = str(Path(__file__).resolve().parents[2])


def decide(tool, tool_input, sandbox="/tmp/scn-x"):
    payload = json.dumps({"tool_name": tool, "tool_input": tool_input, "cwd": sandbox})
    out = subprocess.run([sys.executable, "-I", str(GUARD), REPO], input=payload,
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)["hookSpecificOutput"]["permissionDecision"] if out.strip() else None


class Guard(unittest.TestCase):
    def test_denies_a_bash_read_of_the_home_settings(self):
        cmd = "cat .bosi-skills/code.md ~/.bosi-skills/code.md 2>/dev/null"
        self.assertEqual(decide("Bash", {"command": cmd}), "deny")

    def test_denies_home_variable_forms(self):
        self.assertEqual(decide("Bash", {"command": "cat $HOME/.bosi-skills/x.md"}), "deny")
        self.assertEqual(decide("Bash", {"command": "ls ${HOME}/.bosi-skills"}), "deny")

    def test_denies_an_absolute_home_path(self):
        path = f"{Path.home()}/.bosi-skills/code.md"
        self.assertEqual(decide("Read", {"file_path": path}), "deny")

    def test_denies_installed_skills_and_plugins(self):
        home = Path.home()
        self.assertEqual(decide("Read", {"file_path": f"{home}/.claude/plugins/cache/x/plan-work/SKILL.md"}), "deny")
        self.assertEqual(decide("Glob", {"pattern": "**/*plan*", "path": f"{home}/.claude"}), "deny")
        self.assertEqual(decide("Bash", {"command": "ls -R ~/.claude/skills"}), "deny")

    def test_denies_the_skills_repo(self):
        self.assertEqual(decide("Read", {"file_path": f"{REPO}/skills/planning/plan-work/SKILL.md"}), "deny")

    def test_allows_the_sandbox_settings(self):
        self.assertIsNone(decide("Read", {"file_path": "/tmp/scn-x/.bosi-skills/code.md"}))
        self.assertIsNone(decide("Bash", {"command": "cat .bosi-skills/code.md"}))

    def test_allows_unrelated_calls(self):
        self.assertIsNone(decide("Bash", {"command": "git status"}))


class Install(unittest.TestCase):
    def test_writes_a_pre_tool_use_hook(self):
        with tempfile.TemporaryDirectory() as d:
            guard_home_settings(Path(d))
            settings = json.loads((Path(d) / ".claude/settings.json").read_text())
            commands = [h["command"] for e in settings["hooks"]["PreToolUse"] for h in e["hooks"]]
            self.assertTrue(any("home_settings_guard.py" in c for c in commands))
            self.assertFalse(any(REPO + "/evals" in c for c in commands))
            self.assertTrue((Path(d) / ".claude/home_settings_guard.py").exists())

    def test_keeps_settings_a_scenario_seeded(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / ".claude").mkdir()
            (Path(d) / ".claude/settings.json").write_text(json.dumps({"env": {"A": "1"}}))
            guard_home_settings(Path(d))
            settings = json.loads((Path(d) / ".claude/settings.json").read_text())
            self.assertEqual(settings["env"], {"A": "1"})
            self.assertIn("PreToolUse", settings["hooks"])


if __name__ == "__main__":
    unittest.main()
