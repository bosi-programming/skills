import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "split-config.py"

OLD = """---
work-summary:
  outputDir: ~/notes
  values:
    - slug: be-kind
      text: "Kind."
ship-pr:
  draft: true
---

# Settings for bosi-programming-skills

Read by the skills.

## work-summary

- Tag with care.

### Detail

More.

## judge

- Check the ADR.
"""


def run(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True)


class SplitConfigTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.source = self.root / ".bosi-skills.md"
        self.source.write_text(OLD)
        self.dest = self.root / ".bosi-skills"

    def tearDown(self):
        self.tmp.cleanup()

    def test_group_keys_become_flat_frontmatter_with_guidance(self):
        result = run(self.source, self.dest)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            (self.dest / "work-summary.md").read_text(),
            "---\noutputDir: ~/notes\nvalues:\n  - slug: be-kind\n    text: \"Kind.\"\n---\n\n"
            "## Guidance\n\n- Tag with care.\n\n### Detail\n\nMore.\n\n## Learnings\n",
        )

    def test_group_with_no_section_gets_empty_guidance(self):
        run(self.source, self.dest)
        self.assertEqual((self.dest / "ship-pr.md").read_text(), "---\ndraft: true\n---\n\n## Guidance\n\n## Learnings\n")

    def test_section_with_no_keys_gets_no_frontmatter(self):
        run(self.source, self.dest)
        self.assertEqual((self.dest / "judge.md").read_text(), "## Guidance\n\n- Check the ADR.\n\n## Learnings\n")

    def test_prose_before_first_section_goes_to_readme(self):
        run(self.source, self.dest)
        self.assertEqual((self.dest / "README.md").read_text(), "# Settings for bosi-programming-skills\n\nRead by the skills.\n")

    def test_lists_each_file_written(self):
        result = run(self.source, self.dest)
        self.assertEqual(sorted(result.stdout.split()), sorted(str(self.dest / name) for name in ["README.md", "judge.md", "ship-pr.md", "work-summary.md"]))

    def test_refuses_to_overwrite_and_writes_nothing(self):
        self.dest.mkdir()
        (self.dest / "ship-pr.md").write_text("mine\n")
        result = run(self.source, self.dest)
        self.assertEqual(result.returncode, 1)
        self.assertIn("ship-pr.md", result.stderr)
        self.assertEqual((self.dest / "ship-pr.md").read_text(), "mine\n")
        self.assertFalse((self.dest / "work-summary.md").exists())

    def test_missing_source_fails(self):
        result = run(self.root / "nope.md", self.dest)
        self.assertEqual(result.returncode, 1)
        self.assertFalse(self.dest.exists())


if __name__ == "__main__":
    unittest.main()
