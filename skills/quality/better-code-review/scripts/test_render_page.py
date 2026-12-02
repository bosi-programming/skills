import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "render_page.py"
SPEC = importlib.util.spec_from_file_location("render_page", SCRIPT)
render_page = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(render_page)


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True).stdout.strip()


def make_repo(root):
    repo = Path(root) / "app"
    repo.mkdir()
    git(repo, "init", "-q", "-b", "main")
    git(repo, "config", "user.email", "e@example.com")
    git(repo, "config", "user.name", "e")
    lines = [f"line {n}" for n in range(1, 21)]
    (repo / "total.ts").write_text("\n".join(lines) + "\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "start")
    base = git(repo, "rev-parse", "HEAD")
    lines[9] = "const total = a < b && c;"
    (repo / "total.ts").write_text("\n".join(lines) + "\n")
    git(repo, "commit", "-qam", "change")
    return repo, base


def finding(title="Title says the problem", **extra):
    base = {"title": title, "sections": [{"heading": "What happens now", "body": "It breaks at `total.ts:10`."}]}
    base.update(extra)
    return base


def review(**extra):
    base = {
        "repo": "org/app", "pr": "feature/foo", "prUrl": "https://github.com/org/app/pull/7",
        "prefix": "feat(total):", "title": "add totals",
        "spec": {
            "defects": [finding(user="Nobody, today.")],
            "criteria": [{"id": "AC1", "name": "totals add", "status": "met", "body": "Adds at `total.ts:10`."}],
        },
        "standards": {"hard": [finding(rule={"doc": "Clean Code.md", "line": 4, "text": "Name things."})]},
        "tests": {"skipped": "the diff touches no test file and changes no behaviour"},
        "notVerified": [{"title": "No lint ran", "missing": "Lint was not run.", "settle": "Run `pnpm lint`."}],
    }
    base.update(extra)
    return base


class Render(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo, self.base = make_repo(self.tmp.name)
        self.out = Path(self.tmp.name) / "fresh" / "scratch"

    def tearDown(self):
        self.tmp.cleanup()

    def render(self, data):
        return render_page.render(data, self.repo, self.base, self.out)

    def test_slug_and_missing_directory(self):
        report, refs = self.render(review())
        self.assertEqual(report.name, "review-feature-foo.html")
        self.assertEqual(refs.name, "review-feature-foo-refs.html")
        self.assertIn('href="review-feature-foo.html"', refs.read_text())

    def test_slug_falls_back_to_the_ref(self):
        data = review(pr=None, ref="feature/discount")
        self.assertEqual(self.render(data)[0].name, "review-feature-discount.html")

    def test_keeps_the_template_head_and_script(self):
        page = self.render(review())[0].read_text()
        self.assertIn(":root", page)
        self.assertIn("<noscript>", page)
        self.assertIn('role="tablist"', page)
        self.assertNotIn("{{", page)

    def test_refs_page_puts_the_report_stylesheet_first(self):
        refs = self.render(review())[1].read_text()
        self.assertLess(refs.index(":root"), refs.index(".snip{"))

    def test_three_tabs_and_skipped_axis_callout(self):
        page = self.render(review())[0].read_text()
        for axis in ("spec", "standards", "tests"):
            self.assertIn(f'id="tab-{axis}"', page)
            self.assertIn(f'<section id="{axis}"', page)
        self.assertIn("no tests to review", page)

    def test_empty_groups_are_dropped(self):
        page = self.render(review())[0].read_text()
        self.assertIn("Implementation defects", page)
        self.assertNotIn("<h2>Partial</h2>", page)
        self.assertNotIn("Flagged, not condemned", page)

    def test_severity_order(self):
        data = review(standards={"hard": [finding("H")], "flagged": [finding("F")], "judgement": [finding("J")]})
        page = self.render(data)[0].read_text()
        self.assertLess(page.index("Hard violations"), page.index("Flagged, not condemned"))
        self.assertLess(page.index("Flagged, not condemned"), page.index("Judgement calls · baselines"))

    def test_spec_card_opens_with_user_impact(self):
        page = self.render(review())[0].read_text()
        card = page[page.index("Title says the problem"):]
        self.assertLess(card.index('class="user"'), card.index("What happens now"))

    def test_spec_card_without_user_impact_is_refused(self):
        data = review(spec={"defects": [finding()]})
        with self.assertRaises(ValueError):
            self.render(data)

    def test_not_verified_needs_a_settle(self):
        with self.assertRaises(ValueError):
            self.render(review(notVerified=[{"title": "x", "missing": "y"}]))

    def test_every_card_ships_shut(self):
        page = self.render(review())[0].read_text()
        self.assertGreater(page.count("<details>"), 2)
        self.assertNotIn("<details open", page)

    def test_tallies_are_counted(self):
        page = self.render(review())[0].read_text()
        self.assertIn("1 / 1 criteria met", page)
        self.assertIn("1 hard violations", page)

    def test_text_is_escaped(self):
        data = review(spec={"defects": [finding("a <b> & c", user="x")]})
        page = self.render(data)[0].read_text()
        self.assertIn("a &lt;b&gt; &amp; c", page)

    def test_reference_links_to_its_excerpt(self):
        report, refs = self.render(review())
        page, refs_page = report.read_text(), refs.read_text()
        self.assertIn('href="review-feature-foo-refs.html#ref-1"', page)
        self.assertIn('id="ref-1"', refs_page)
        self.assertIn("const total = a &lt; b &amp;&amp; c;", refs_page)

    def test_excerpt_has_three_lines_each_side_and_marks_added_lines(self):
        refs = self.render(review())[1].read_text()
        snip = refs[refs.index('id="ref-1"'):]
        snip = snip[:snip.index("</table>")]
        numbers = [int(n) for n in __import__("re").findall(r'class="ln">(\d+)<', snip)]
        self.assertEqual(numbers, list(range(7, 14)))
        self.assertEqual(snip.count('<td class="mk">+</td>'), 1)
        self.assertIn('class="add hit"', snip)

    def test_short_excerpt_says_so(self):
        data = review(spec={"defects": [finding(user="x", sections=[{"heading": "h", "body": "`total.ts:19`"}])]})
        refs = self.render(data)[1].read_text()
        self.assertIn("short of three lines, end of file", refs)

    def test_unresolved_reference_stays_unlinked_and_is_listed(self):
        data = review(spec={"defects": [finding(user="x", sections=[{"heading": "h", "body": "See `other/repo.ts:3`."}])]})
        report, refs = self.render(data)
        self.assertNotIn("other/repo.ts:3</a>", report.read_text())
        self.assertIn("other/repo.ts:3", refs.read_text().split("<footer>")[1])

    def test_cli_prints_both_paths(self):
        data = Path(self.tmp.name) / "review.json"
        data.write_text(json.dumps(review()))
        proc = subprocess.run(["python3", str(SCRIPT), str(data), "--repo", str(self.repo), "--base", self.base,
                               "--out", str(self.out)], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("review-feature-foo.html", proc.stdout)
        self.assertIn("review-feature-foo-refs.html", proc.stdout)

    def test_cli_rejects_bad_input_with_exit_2(self):
        data = Path(self.tmp.name) / "review.json"
        data.write_text(json.dumps(review(spec={"defects": [finding()]})))
        proc = subprocess.run(["python3", str(SCRIPT), str(data), "--repo", str(self.repo), "--base", self.base,
                               "--out", str(self.out)], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 2)
        self.assertIn("user", proc.stderr)


if __name__ == "__main__":
    unittest.main()
