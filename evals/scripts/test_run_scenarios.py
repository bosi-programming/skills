import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from run_scenarios import (
    arm_prompt,
    command,
    cost_summary,
    discover,
    final,
    grade,
    install_skill,
    install_tree,
    run_env,
    run_setup,
    seed,
    substitute,
    tool_calls,
    touched_settings,
)


def scenario(**extra):
    base = {"name": "s", "description": "", "prompt": "p", "assertions": []}
    base.update(extra)
    return base


class Substitute(unittest.TestCase):
    def test_fills_date_and_sandbox(self):
        out = substitute("{DATE} at {SANDBOX}", {"DATE": "2026-12-02", "SANDBOX": "/tmp/x"})
        self.assertEqual(out, "2026-12-02 at /tmp/x")

    def test_leaves_unknown_placeholders(self):
        self.assertEqual(substitute("{OUTPUT_DIR}", {"DATE": "d"}), "{OUTPUT_DIR}")


class Grade(unittest.TestCase):
    def check(self, assertion, text, sandbox=None):
        return grade(scenario(assertions=[assertion]), text, sandbox or Path("/nonexistent"), {})[0]["passed"]

    def test_contains_is_case_sensitive(self):
        self.assertTrue(self.check({"type": "contains", "value": "PROJ-42"}, "key PROJ-42"))
        self.assertFalse(self.check({"type": "contains", "value": "PROJ-42"}, "key proj-42"))

    def test_contains_any(self):
        a = {"type": "contains_any", "values": ["x", "y"]}
        self.assertTrue(self.check(a, "has y"))
        self.assertFalse(self.check(a, "has z"))

    def test_not_contains(self):
        a = {"type": "not_contains", "value": "commit -m"}
        self.assertTrue(self.check(a, "git commit -F msg"))
        self.assertFalse(self.check(a, "git commit -m hi"))

    def test_not_contains_any(self):
        a = {"type": "not_contains_any", "values": ["a1", "b2"]}
        self.assertTrue(self.check(a, "c3"))
        self.assertFalse(self.check(a, "b2"))

    def test_file_exists_reads_the_sandbox_with_placeholders(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "2026-12-02-x.md").write_text("")
            a = {"type": "file_exists", "value": "{DATE}-x.md"}
            r = grade(scenario(assertions=[a]), "", Path(d), {"DATE": "2026-12-02"})
            self.assertTrue(r[0]["passed"])
            a = {"type": "file_exists", "value": "{DATE}-y.md"}
            r = grade(scenario(assertions=[a]), "", Path(d), {"DATE": "2026-12-02"})
            self.assertFalse(r[0]["passed"])

    def test_tool_called_counts_calls_by_name(self):
        a = {"type": "tool_called", "value": "Agent", "min": 2}
        two = [{"name": "Agent", "input": {}, "error": False}, {"name": "Read", "input": {}, "error": False},
               {"name": "Agent", "input": {}, "error": False}]
        self.assertTrue(grade(scenario(assertions=[a]), "", Path("."), {}, two)[0]["passed"])
        self.assertFalse(grade(scenario(assertions=[a]), "", Path("."), {}, two[:2])[0]["passed"])

    def test_tool_called_defaults_to_one_and_skips_errors(self):
        a = {"type": "tool_called", "value": "Agent"}
        failed = [{"name": "Agent", "input": {}, "error": True}]
        self.assertFalse(grade(scenario(assertions=[a]), "", Path("."), {}, failed)[0]["passed"])
        self.assertFalse(grade(scenario(assertions=[a]), "", Path("."), {})[0]["passed"])

    def test_unknown_type_fails_loudly(self):
        with self.assertRaises(ValueError):
            self.check({"type": "regex", "value": "x"}, "x")


class Shell(unittest.TestCase):
    def test_passes_on_exit_zero(self):
        with tempfile.TemporaryDirectory() as d:
            a = {"type": "shell", "command": "test -d {SANDBOX}"}
            self.assertTrue(grade(scenario(assertions=[a]), "", Path(d), {"SANDBOX": d})[0]["passed"])
            a = {"type": "shell", "command": "test -e nope"}
            self.assertFalse(grade(scenario(assertions=[a]), "", Path(d), {})[0]["passed"])

    def test_checks_stdout(self):
        with tempfile.TemporaryDirectory() as d:
            a = {"type": "shell", "command": "echo 'revert(x): y [PROJ-99]'", "contains": "[PROJ-99]"}
            self.assertTrue(grade(scenario(assertions=[a]), "", Path(d), {})[0]["passed"])
            a = {"type": "shell", "command": "echo '[PROJ-12]'", "not_contains": "[PROJ-12]"}
            self.assertFalse(grade(scenario(assertions=[a]), "", Path(d), {})[0]["passed"])


class Setup(unittest.TestCase):
    def test_runs_in_the_sandbox_with_placeholders(self):
        with tempfile.TemporaryDirectory() as d:
            run_setup(scenario(setup=["mkdir web", "echo {DATE} > web/a"]), Path(d), {"DATE": "2026-12-02"})
            self.assertEqual((Path(d) / "web" / "a").read_text().strip(), "2026-12-02")

    def test_a_failing_step_raises(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(RuntimeError):
                run_setup(scenario(setup=["false"]), Path(d), {})


class Env(unittest.TestCase):
    def test_gh_is_logged_out(self):
        env = run_env(Path("/tmp/sb"))
        self.assertEqual(env["GH_CONFIG_DIR"], "/tmp/sb/.gh-config")
        self.assertNotIn("GH_TOKEN", env)
        self.assertNotIn("GITHUB_TOKEN", env)
        self.assertNotIn("CLAUDECODE", env)

    def test_prepends_scenario_path_dirs_inside_the_sandbox(self):
        env = run_env(Path("/tmp/sb"), {"path": ["bin"]})
        self.assertTrue(env["PATH"].startswith("/tmp/sb/bin:"))

    def test_no_path_key_keeps_path(self):
        import os
        self.assertEqual(run_env(Path("/tmp/sb"), {})["PATH"], os.environ["PATH"])


class Seed(unittest.TestCase):
    def test_writes_seed_files_with_placeholders(self):
        with tempfile.TemporaryDirectory() as d:
            seed(scenario(seed_files={"{DATE}-a.md": "hi {DATE}"}), Path(d), {"DATE": "2026-12-02"})
            self.assertEqual((Path(d) / "2026-12-02-a.md").read_text(), "hi 2026-12-02")


class Install(unittest.TestCase):
    def test_copies_the_skill_without_its_evals(self):
        with tempfile.TemporaryDirectory() as src, tempfile.TemporaryDirectory() as dst:
            skill = Path(src) / "plan-work"
            (skill / "evals").mkdir(parents=True)
            (skill / "references").mkdir()
            (skill / "SKILL.md").write_text("x")
            (skill / "references" / "r.md").write_text("r")
            (skill / "evals" / "scenario-01.json").write_text("{}")
            install_skill(skill, Path(dst))
            root = Path(dst) / ".claude" / "skills" / "plan-work"
            self.assertTrue((root / "SKILL.md").exists())
            self.assertTrue((root / "references" / "r.md").exists())
            self.assertFalse((root / "evals").exists())


class Scope(unittest.TestCase):
    def test_ignore_case(self):
        a = {"type": "contains_any", "values": ["nothing blocking"], "ignore_case": True}
        self.assertTrue(grade(scenario(assertions=[a]), "Nothing blocking.", Path("."), {})[0]["passed"])
        self.assertTrue(grade(scenario(assertions=[{"type": "not_contains", "value": "grafana", "ignore_case": True}]),
                              "ok", Path("."), {})[0]["passed"])
        self.assertFalse(grade(scenario(assertions=[{"type": "not_contains", "value": "grafana", "ignore_case": True}]),
                               "Grafana", Path("."), {})[0]["passed"])

    def test_before_reads_only_the_text_above_the_marker(self):
        a = {"type": "not_contains", "value": "Grafana", "before": "---"}
        text = "## Weekly Update\nfine\n---\n- left out Grafana\n"
        self.assertTrue(grade(scenario(assertions=[a]), text, Path("."), {})[0]["passed"])
        self.assertFalse(grade(scenario(assertions=[a]), "Grafana\n---\n", Path("."), {})[0]["passed"])

    def test_before_needs_the_marker_on_its_own_line(self):
        a = {"type": "not_contains", "value": "x", "before": "---"}
        self.assertFalse(grade(scenario(assertions=[a]), "a --- b x", Path("."), {})[0]["passed"])


class InstallTree(unittest.TestCase):
    def test_keeps_the_plugin_layout_so_relative_links_resolve(self):
        with tempfile.TemporaryDirectory() as src, tempfile.TemporaryDirectory() as dst:
            for rel in ("factory/assembly-line", "foundations/setup/references"):
                (Path(src) / rel).mkdir(parents=True)
            (Path(src) / "factory/assembly-line/SKILL.md").write_text("x")
            (Path(src) / "factory/assembly-line/evals").mkdir()
            (Path(src) / "foundations/setup/SKILL.md").write_text("x")
            (Path(src) / "foundations/setup/references/config.md").write_text("c")
            plugin = install_tree(Path(src), Path(dst))
            skill = plugin / "skills" / "factory" / "assembly-line"
            self.assertTrue((skill / "../../foundations/setup/references/config.md").resolve().exists())
            self.assertFalse((skill / "evals").exists())
            manifest = json.loads((plugin / ".claude-plugin" / "plugin.json").read_text())
            self.assertEqual(manifest["skills"], ["./skills/factory/assembly-line", "./skills/foundations/setup"])

    def test_command_loads_the_plugin(self):
        cmd = command(scenario(), "p", "m", plugin_dir=Path("/x/plugin"))
        self.assertEqual(cmd[cmd.index("--plugin-dir") + 1], "/x/plugin")
        self.assertNotIn("--plugin-dir", command(scenario(), "p", "m"))

    def test_with_arm_uses_the_plugin_namespace(self):
        self.assertEqual(arm_prompt("run it", "assembly-line", "with", namespace="bosi"), "/bosi:assembly-line run it")
        self.assertEqual(arm_prompt("/assembly-line run it", "assembly-line", "without", namespace="bosi"), "run it")


class Command(unittest.TestCase):
    def test_without_allow_tools_blocks_writes(self):
        cmd = command(scenario(), "p", "m")
        self.assertIn("--disallowed-tools", cmd)
        self.assertIn("Write", cmd)
        self.assertIn("--strict-mcp-config", cmd)

    def test_gh_is_always_denied(self):
        for sc in (scenario(), scenario(allow_tools=["Bash(git:*)"])):
            self.assertIn("Bash(gh:*)", command(sc, "p", "m"))

    def test_allow_tools_are_passed(self):
        cmd = command(scenario(allow_tools=["Write", "Bash(ls:*)"]), "p", "m")
        i = cmd.index("--allowed-tools")
        self.assertEqual(cmd[i + 1:i + 3], ["Write", "Bash(ls:*)"])
        blocked = cmd[cmd.index("--disallowed-tools") + 1:]
        self.assertNotIn("Write", blocked)
        self.assertNotIn("Bash", blocked)


    def test_allowing_agent_points_the_run_at_tool_search(self):
        cmd = command(scenario(allow_tools=["Read", "Agent"]), "p", "m")
        note = cmd[cmd.index("--append-system-prompt") + 1]
        self.assertIn("select:Agent", note)

    def test_no_agent_no_note(self):
        self.assertNotIn("--append-system-prompt", command(scenario(allow_tools=["Read"]), "p", "m"))


class ArmPrompt(unittest.TestCase):
    def test_without_arm_never_starts_with_a_dash(self):
        self.assertEqual(arm_prompt("/uml --diagrams=usecase", "uml", "without"), " --diagrams=usecase")

    def test_with_arm_invokes_the_skill(self):
        self.assertEqual(arm_prompt("Give me a summary.", "week-summary", "with"), "/week-summary Give me a summary.")

    def test_a_prompt_that_already_invokes_it_is_left_alone(self):
        self.assertEqual(arm_prompt("/plan-work plan X", "plan-work", "with"), "/plan-work plan X")

    def test_without_arm_strips_the_invocation(self):
        self.assertEqual(arm_prompt("/plan-work plan X", "plan-work", "without"), "plan X")
        self.assertEqual(arm_prompt("Give me a summary.", "week-summary", "without"), "Give me a summary.")


class HomeSettings(unittest.TestCase):
    def test_home_settings_are_denied_in_both_modes(self):
        for sc in (scenario(), scenario(allow_tools=["Write"])):
            cmd = command(sc, "p", "m")
            self.assertIn("Read(~/.bosi-skills/**)", cmd)
            self.assertIn("Glob(~/.bosi-skills/**)", cmd)
            self.assertIn("Grep(~/.bosi-skills/**)", cmd)


class Transcript(unittest.TestCase):
    def lines(self, *inputs):
        return [json.dumps({"type": "assistant", "message": {"content": [
            {"type": "tool_use", "name": "Read", "input": i}]}}) for i in inputs]

    def test_tool_calls(self):
        calls = tool_calls(self.lines({"file_path": "/a"}))
        self.assertEqual([(c["name"], c["input"]) for c in calls], [("Read", {"file_path": "/a"})])

    def test_settings_outside_the_sandbox_are_flagged(self):
        calls = tool_calls(self.lines({"file_path": "/home/u/.bosi-skills/x.md"}))
        self.assertTrue(touched_settings(calls, Path("/tmp/sb")))

    def test_odd_lines_are_skipped(self):
        lines = ['{"type": "system", "message": "hello"}', '[1, 2]', '"text"'] + self.lines({"file_path": "/a"})
        self.assertEqual(len(tool_calls(lines)), 1)

    def test_a_denied_read_is_not_a_leak(self):
        lines = [
            json.dumps({"type": "assistant", "message": {"content": [
                {"type": "tool_use", "id": "t1", "name": "Read",
                 "input": {"file_path": "/home/u/.bosi-skills/x.md"}}]}}),
            json.dumps({"type": "user", "message": {"content": [
                {"type": "tool_result", "tool_use_id": "t1", "is_error": True, "content": "denied"}]}}),
        ]
        self.assertFalse(touched_settings(tool_calls(lines), Path("/tmp/sb")))

    def test_a_relative_glob_stays_in_the_sandbox(self):
        calls = tool_calls(self.lines({"pattern": "**/.bosi-skills/*"}))
        self.assertFalse(touched_settings(calls, Path("/tmp/sb")))

    def test_home_shorthand_is_flagged(self):
        calls = tool_calls(self.lines({"command": "cat ~/.bosi-skills/work-summary.md"}))
        self.assertTrue(touched_settings(calls, Path("/tmp/sb")))
        calls = tool_calls(self.lines({"command": "cat $HOME/.bosi-skills/work-summary.md"}))
        self.assertTrue(touched_settings(calls, Path("/tmp/sb")))

    def test_final_is_the_last_result_event(self):
        lines = [json.dumps({"type": "result", "result": "writers running"}),
                 json.dumps({"type": "assistant", "message": {"content": []}}),
                 json.dumps({"type": "result", "result": "relay stopped"})]
        self.assertEqual(final(lines)["result"], "relay stopped")

    def test_settings_inside_the_sandbox_are_fine(self):
        calls = tool_calls(self.lines({"file_path": "/tmp/sb/.bosi-skills/x.md"}))
        self.assertFalse(touched_settings(calls, Path("/tmp/sb")))


class Discover(unittest.TestCase):
    def test_finds_every_scenario_in_the_repo(self):
        found = discover(None, None)
        self.assertGreaterEqual(len(found), 37)
        self.assertTrue(all(s["path"].name.startswith("scenario-") for s in found))

    def test_filters_by_skill(self):
        found = discover(["ship-pr"], None)
        self.assertEqual({s["skill"] for s in found}, {"ship-pr"})


class CostSummary(unittest.TestCase):
    def rec(self, arm, scenario, cost, skill="k"):
        return {"skill": skill, "scenario": scenario, "arm": arm, "cost": cost}

    def test_mean_cost_per_trial_by_arm(self):
        out = cost_summary([
            self.rec("with", "a", 1.0), self.rec("with", "a", 3.0),
            self.rec("without", "a", 1.0),
        ])
        self.assertEqual(out["with"], {"trials": 2, "mean": 2.0})
        self.assertEqual(out["without"], {"trials": 1, "mean": 1.0})

    def test_ratio_pairs_scenarios_both_arms_ran(self):
        out = cost_summary([
            self.rec("with", "a", 2.0), self.rec("with", "a", 4.0),
            self.rec("without", "a", 1.0),
            self.rec("with", "b", 10.0),
        ])
        self.assertEqual(out["ratio"], 3.0)
        self.assertEqual(out["paired"], 1)

    def test_trials_without_cost_are_left_out(self):
        out = cost_summary([self.rec("with", "a", None), self.rec("with", "a", 2.0)])
        self.assertEqual(out["with"], {"trials": 1, "mean": 2.0})
        self.assertIsNone(out["ratio"])


if __name__ == "__main__":
    unittest.main()
