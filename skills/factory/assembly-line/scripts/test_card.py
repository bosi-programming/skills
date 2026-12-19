import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "card.py"

CARD = """---
ticket: 'BOS-1'
stage: 'plan' # current stage
---
# Title

## Decisions

- one

## Decisions log

- logged

## Plan

Intro

### Sub

sub body

```
## Decisions
```

more plan

## Last

end
"""


class Card(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.card = self.root / "card.md"
        self.card.write_text(CARD)

    def tearDown(self):
        self.tmp.cleanup()

    def run_card(self, *args, stdin=None):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *map(str, args)],
            input=stdin, capture_output=True, text=True, check=False, timeout=60,
        )

    def body_file(self, text):
        path = self.root / "body.md"
        path.write_text(text)
        return path

    def test_read_without_names_prints_frontmatter_only(self):
        result = self.run_card("read", self.card)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "---\nticket: 'BOS-1'\nstage: 'plan' # current stage\n---\n")

    def test_read_exact_heading_not_substring(self):
        result = self.run_card("read", self.card, "Decisions")
        self.assertIn("## Decisions\n\n- one\n", result.stdout)
        self.assertNotIn("logged", result.stdout)
        self.assertEqual(result.stdout.count("## Decisions"), 1)

    def test_read_log_heading(self):
        result = self.run_card("read", self.card, "Decisions log")
        self.assertIn("## Decisions log\n\n- logged\n", result.stdout)
        self.assertNotIn("- one", result.stdout)

    def test_read_keeps_subheadings_and_ignores_fenced_heading(self):
        result = self.run_card("read", self.card, "Plan")
        self.assertIn("### Sub", result.stdout)
        self.assertIn("more plan", result.stdout)
        self.assertNotIn("end", result.stdout)

    def test_read_in_card_order(self):
        result = self.run_card("read", self.card, "Last", "Decisions")
        self.assertLess(result.stdout.index("## Decisions"), result.stdout.index("## Last"))

    def test_read_missing_section_prints_nothing_for_it(self):
        result = self.run_card("read", self.card, "Nope")
        self.assertEqual(result.returncode, 0)
        self.assertNotIn("Nope", result.stdout)
        self.assertTrue(result.stdout.startswith("---\n"))

    def test_read_trailing_spaces_in_heading_ignored(self):
        self.card.write_text(CARD.replace("## Last\n", "## Last   \n"))
        result = self.run_card("read", self.card, "Last")
        self.assertIn("end", result.stdout)

    def test_write_replaces_body_keeps_heading_and_blank_line(self):
        result = self.run_card("write", self.card, "Decisions", self.body_file("new\n"))
        self.assertEqual(result.returncode, 0, result.stderr)
        text = self.card.read_text()
        self.assertIn("## Decisions\n\nnew\n\n## Decisions log\n", text)
        self.assertNotIn("- one", text)
        self.assertIn("- logged", text)

    def test_write_does_not_duplicate_sections(self):
        self.run_card("write", self.card, "Decisions", self.body_file("new\n"))
        self.assertEqual(self.card.read_text().count("\n\n## Decisions\n"), 1)

    def test_write_replaces_section_with_subheadings_and_fence(self):
        self.run_card("write", self.card, "Plan", self.body_file("fresh\n"))
        text = self.card.read_text()
        self.assertIn("## Plan\n\nfresh\n\n## Last\n", text)
        self.assertNotIn("### Sub", text)

    def test_write_missing_section_appended(self):
        self.run_card("write", self.card, "New", self.body_file("body\n"))
        text = self.card.read_text()
        self.assertTrue(text.endswith("end\n\n## New\n\nbody\n"), text)

    def test_write_from_stdin(self):
        result = self.run_card("write", self.card, "Last", "-", stdin="from stdin\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(self.card.read_text().endswith("## Last\n\nfrom stdin\n"))

    def test_append_adds_before_trailing_blank_lines(self):
        self.run_card("append", self.card, "Decisions", self.body_file("- two\n"))
        self.assertIn("## Decisions\n\n- one\n- two\n\n## Decisions log", self.card.read_text())

    def test_append_missing_section_created(self):
        self.run_card("append", self.card, "Extra", self.body_file("- a\n"))
        self.assertTrue(self.card.read_text().endswith("## Extra\n\n- a\n"))

    def test_append_from_stdin(self):
        self.run_card("append", self.card, "Last", "-", stdin="- piped\n")
        self.assertTrue(self.card.read_text().endswith("end\n- piped\n"))

    def test_read_heading_prefix_in_name_matches_section(self):
        result = self.run_card("read", self.card, "## Decisions")
        self.assertIn("## Decisions\n\n- one\n", result.stdout)
        self.assertNotIn("logged", result.stdout)

    def test_append_heading_prefix_in_name_adds_to_existing_section(self):
        self.run_card("append", self.card, "## Decisions", self.body_file("- two\n"))
        text = self.card.read_text()
        self.assertIn("## Decisions\n\n- one\n- two\n\n## Decisions log", text)
        self.assertNotIn("## ## ", text)

    def test_write_heading_prefix_in_name_replaces_existing_section(self):
        self.run_card("write", self.card, "## Plan", self.body_file("fresh\n"))
        text = self.card.read_text()
        self.assertIn("## Plan\n\nfresh\n\n## Last\n", text)
        self.assertNotIn("## ## ", text)

    def test_append_heading_prefix_in_new_name_creates_plain_heading(self):
        self.run_card("append", self.card, "## Extra", self.body_file("- a\n"))
        text = self.card.read_text()
        self.assertTrue(text.endswith("\n## Extra\n\n- a\n"), text)
        self.assertNotIn("## ## ", text)

    def test_set_keeps_comment(self):
        result = self.run_card("set", self.card, "stage", "code")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("stage: 'code' # current stage\n", self.card.read_text())

    def test_set_adds_new_key_before_closing_fence(self):
        self.run_card("set", self.card, "pr", "http://x")
        self.assertIn("# current stage\npr: 'http://x'\n---\n# Title", self.card.read_text())

    def test_set_list_value_written_as_is(self):
        self.run_card("set", self.card, "tags", "[a, b]")
        self.assertIn("tags: [a, b]\n", self.card.read_text())

    def test_set_does_not_touch_body(self):
        self.run_card("set", self.card, "ticket", "BOS-2")
        text = self.card.read_text()
        self.assertIn("ticket: 'BOS-2'\n", text)
        self.assertEqual(text.split("---\n", 2)[2], CARD.split("---\n", 2)[2])

    def test_usage_errors_exit_2(self):
        for args in ([], ["read"], ["bogus", "x"], ["write", str(self.card), "A"], ["set", str(self.card), "k"]):
            result = self.run_card(*args)
            self.assertEqual(result.returncode, 2, args)
            self.assertIn("usage", result.stdout + result.stderr)

    def test_unreadable_card_exits_1(self):
        result = self.run_card("read", self.root / "missing.md")
        self.assertEqual(result.returncode, 1)
        self.assertIn("card", result.stderr)


if __name__ == "__main__":
    unittest.main()
