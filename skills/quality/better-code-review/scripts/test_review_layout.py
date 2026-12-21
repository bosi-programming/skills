import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name('review_layout.py').resolve()


class ReviewLayout(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
        self.env['HOME'] = tmp.name
        self.git('init', '-q', '-b', 'main')
        self.commit({'src/display.py': 'before\n'})
        self.base = self.git('rev-parse', 'HEAD')

    def git(self, *args):
        return subprocess.check_output(['git', '-c', 'user.name=Test', '-c', 'user.email=test@example.org',
                                        *args], cwd=self.root, env=self.env, text=True).strip()

    def commit(self, files):
        for name, body in files.items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(body if isinstance(body, bytes) else body.encode())
        self.git('add', '.')
        self.git('commit', '-qm', 'change')

    def mode(self, base=None):
        return subprocess.check_output([sys.executable, SCRIPT, base or self.base],
                                       cwd=self.root, env=self.env, text=True).strip()

    def test_small_source_and_test_share_one_reviewer(self):
        self.commit({'src/display.py': 'after\n', 'src/test_display.py': 'assert display()\n'})
        self.assertEqual(self.mode(), 'compact')
        self.commit({'tests/more.py': 'different folder'})
        self.assertEqual(self.mode(), 'full')

    def test_inclusive_limits_and_deletions(self):
        self.commit({f'src/file{i}': 'line\n' * 30 for i in range(4)})
        self.assertEqual(self.mode(), 'compact')
        self.commit({'src/file0': 'line\n' * 31})
        self.assertEqual(self.mode(), 'full')
        self.commit({'src/file0': 'line\n' * 31 + 'extra\n' * 120})
        self.commit({'src/file0': ''})
        self.assertEqual(self.mode('HEAD~1'), 'full')

    def test_five_files(self):
        self.commit({f'src/file{i}': 'line\n' for i in range(5)})
        self.assertEqual(self.mode(), 'full')

    def test_sensitive_paths_content_and_binary(self):
        for name, body in [('src/login.ts', 'x'), ('src/display.py', 'requirePermission()'),
                           ('src/display.py', 'ordinary'), ('package.json', '{}'),
                           ('src/entry.bin', b'a\0b'), ('src/one.js', 'X' * 40000)]:
            with self.subTest(name=name):
                self.commit({name: body})
                self.assertEqual(self.mode('HEAD~1'), 'full')

    def test_mode_change_does_not_hide_in_a_small_diff(self):
        (self.root / 'src/display.py').chmod(0o755)
        self.git('config', 'core.filemode', 'true')
        self.commit({'src/extra.py': 'line\n'})
        self.assertEqual(self.mode(), 'full')

    def test_bad_or_empty_diff_cannot_select_compact(self):
        self.assertEqual(self.mode('missing'), 'full')
        self.assertEqual(self.mode('HEAD'), 'full')
