import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "github_week.py"

SEARCH_MERGED = [{"title": "Search says merged", "url": "u1", "repository": {"nameWithOwner": "org/web"}, "number": 1}]
SEARCH_CREATED = [
    {"title": "Created, merged later", "url": "u2", "repository": {"nameWithOwner": "org/api"}, "number": 2,
     "additions": 5, "deletions": 1},
]
SEARCH_UPDATED = [
    {"title": "Search missed this merge", "url": "u3", "repository": {"nameWithOwner": "org/api"}, "number": 3,
     "state": "merged"},
    {"title": "Closed unmerged", "url": "u4", "repository": {"nameWithOwner": "org/web"}, "number": 4, "state": "closed"},
    {"title": "Search says merged", "url": "u1", "repository": {"nameWithOwner": "org/web"}, "number": 1,
     "state": "merged"},
]
SEARCH_REVIEWED = [
    {"title": "Reviewed in range", "url": "r1", "repository": {"nameWithOwner": "org/web"}, "number": 10,
     "author": {"login": "ana"}},
    {"title": "Reviewed before range", "url": "r2", "repository": {"nameWithOwner": "org/web"}, "number": 11,
     "author": {"login": "ana"}},
    {"title": "My own PR", "url": "r3", "repository": {"nameWithOwner": "org/api"}, "number": 12,
     "author": {"login": "me"}},
]
API = {
    "repos/org/web/pulls/1": {"merged_at": "2026-06-03T10:00:00Z"},
    "repos/org/api/pulls/2": {"merged_at": "2026-06-12T10:00:00Z"},
    "repos/org/api/pulls/3": {"merged_at": "2026-06-07T23:00:00Z"},
    "repos/org/web/pulls/4": {"merged_at": None},
    "repos/org/web/pulls/10/reviews": [
        {"user": {"login": "me"}, "submitted_at": "2026-06-02T09:00:00Z", "body": "Looks off"},
        {"user": {"login": "bob"}, "submitted_at": "2026-06-02T09:00:00Z", "body": "x"},
    ],
    "repos/org/web/pulls/11/reviews": [{"user": {"login": "me"}, "submitted_at": "2026-05-20T09:00:00Z", "body": ""}],
    "repos/org/web/pulls/10/comments": [
        {"user": {"login": "me"}, "created_at": "2026-06-02T09:01:00Z"},
        {"user": {"login": "me"}, "created_at": "2026-05-30T09:01:00Z"},
    ],
}

FAKE_GH = r'''#!/usr/bin/env python3
import json, sys
args = sys.argv[1:]
data = json.load(open(__file__ + ".json"))
if args[:2] == ["search", "prs"]:
    flags = " ".join(args)
    key = "merged" if "--merged-at" in flags else "created" if "--created" in flags else \
          "reviewed" if "--reviewed-by" in flags else "updated"
    print(json.dumps(data["search"][key]))
elif args[0] == "api":
    path = args[1]
    if path not in data["api"]:
        sys.exit(1)
    print(json.dumps(data["api"][path]))
'''


class GithubWeek(unittest.TestCase):
    def run_script(self, *args):
        with tempfile.TemporaryDirectory() as root:
            gh = Path(root) / "gh"
            gh.write_text(FAKE_GH)
            gh.chmod(0o755)
            (Path(root) / "gh.json").write_text(json.dumps({
                "search": {"merged": SEARCH_MERGED, "created": SEARCH_CREATED, "updated": SEARCH_UPDATED,
                           "reviewed": SEARCH_REVIEWED},
                "api": API}))
            env = {**os.environ, "PATH": f"{root}:{os.environ['PATH']}"}
            proc = subprocess.run(["python3", str(SCRIPT), "--start", "2026-06-01", "--end", "2026-06-07",
                                   "--login", "me", *args], capture_output=True, text=True, env=env)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            return json.loads(proc.stdout)

    def test_compact_preserves_github_data(self):
        self.assertEqual(self.run_script("--compact"), self.run_script())

    def test_merged_comes_from_the_real_merge_date(self):
        out = self.run_script()
        self.assertEqual(sorted(p["number"] for p in out["merged"]), [1, 3])

    def test_created_in_range_merged_later_is_noted_not_counted(self):
        out = self.run_script()
        self.assertEqual([p["number"] for p in out["createdMergedLater"]], [2])

    def test_closed_without_merging_is_marked(self):
        self.assertEqual([p["number"] for p in self.run_script()["closedUnmerged"]], [4])

    def test_reviews_keep_only_in_range_submissions_of_others(self):
        reviews = self.run_script()["reviews"]
        self.assertEqual(reviews["candidates"], 2)
        self.assertEqual([p["number"] for p in reviews["prs"]], [10])
        self.assertEqual(reviews["byAuthor"], {"ana": 1})
        self.assertEqual(reviews["byRepo"], {"org/web": 1})

    def test_comment_counts_stay_in_the_window(self):
        pr = self.run_script()["reviews"]["prs"][0]
        self.assertEqual(pr["inline"], 1)
        self.assertEqual(pr["bodies"], 1)


if __name__ == "__main__":
    unittest.main()
