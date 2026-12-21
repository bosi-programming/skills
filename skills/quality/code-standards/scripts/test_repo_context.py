import json
import os
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SCRIPT = Path(__file__).with_name('repo_context.py').resolve()


class RepoContext(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.repo = self.root / 'repo'
        self.cache = self.root / 'scratch' / 'run'
        self.env = {key: value for key, value in os.environ.items() if not key.startswith('GIT_')}
        self.env['HOME'] = str(self.root)
        self.init(self.repo)

    def init(self, folder):
        subprocess.run(['git', 'init', '-q', str(folder)], env=self.env, check=True)

    def read(self, stamp=None, notes=None, cwd=None, cache=None):
        command = [sys.executable, SCRIPT, cache or self.cache]
        if stamp is not None:
            command.extend(['--remember', stamp])
        output = subprocess.check_output(command, cwd=cwd or self.repo, env=self.env,
                                         input=json.dumps(notes), text=True)
        return json.loads(output)

    def test_hints_never_include_script_bodies_or_source(self):
        (self.repo / 'package.json').write_text(json.dumps({
            'packageManager': 'pnpm@9', 'devDependencies': {'vitest': '^1'},
            'scripts': {'test': 'do not copy', 'unrelated': 'sensitive'},
        }))
        (self.repo / 'tests').mkdir()
        (self.repo / 'CONTRIBUTING.md').write_text('private text')
        (self.repo / '.env').write_text('secret')
        result = self.read()
        self.assertEqual(result['facts'], {'packageManager': 'pnpm', 'runnerHints': ['vitest'],
                                           'scripts': ['test'], 'config': ['package.json'],
                                           'testDirs': ['tests'], 'standards': ['CONTRIBUTING.md']})
        saved = next(self.cache.glob('*.json'))
        self.assertEqual(json.loads(saved.read_text()), result)
        self.assertEqual(saved.stat().st_mode & 0o077, 0)
        mtime = saved.stat().st_mtime_ns
        self.assertEqual(self.read(), result)
        self.assertEqual(saved.stat().st_mtime_ns, mtime)

    def test_config_and_lock_changes_invalidate_but_source_edits_do_not(self):
        config = self.repo / 'ruff.toml'
        config.write_text('select = ["F"]')
        stamp = self.read()['stamp']
        self.read(stamp, {'rules': ['F']})
        (self.repo / 'app.py').write_text('updated')
        self.assertEqual(self.read()['verified']['rules'], ['F'])
        config.write_text('select = ["E"]')
        self.assertEqual(self.read(stamp, {'rules': ['F']}), {'status': 'stale'})
        self.assertEqual(self.read()['verified'], {})
        for path in ['.eslintrc.json', 'TESTING.md', 'pnpm-lock.yaml']:
            file = self.repo / path
            stamp = self.read()['stamp']
            file.touch()
            self.assertNotEqual(stamp, self.read()['stamp'])
            file.unlink()
            self.assertEqual(stamp, self.read()['stamp'])

    def test_package_ancestors_checkout_and_run_isolation(self):
        other = self.root / 'other'
        self.init(other)
        package = self.repo / 'packages' / 'a'
        package.mkdir(parents=True)
        (self.repo / 'tsconfig.json').write_text('{}')
        (package / 'package.json').write_text('{}')
        pkg = self.read(cwd=package)
        self.assertEqual(pkg['facts']['config'], ['packages/a/package.json', 'tsconfig.json'])
        self.read(pkg['stamp'], {'language': 'TypeScript'}, cwd=package)
        self.assertEqual(self.read()['verified'], {})
        self.assertEqual(self.read(cwd=other)['verified'], {})
        self.assertEqual(self.read(cwd=package, cache=self.root / 'second-run')['verified'], {})
        (self.repo / 'tsconfig.json').write_text('{"strict":true}')
        self.assertEqual(self.read(cwd=package)['verified'], {})

    def test_parallel_writers_merge_independent_facts(self):
        stamp = self.read()['stamp']
        with ThreadPoolExecutor(max_workers=3) as pool:
            results = list(pool.map(lambda value: self.read(stamp, value), [
                {'checks': {'test': 'pytest <path>'}}, {'checks': {'lint': 'ruff check <path>'}},
                {'runner': 'pytest', 'testLayout': 'colocated'},
            ]))
        self.assertEqual(results, [{'status': 'saved'}] * 3)
        self.assertEqual(self.read()['verified'], {'runner': 'pytest', 'testLayout': 'colocated',
                                                   'checks': {'test': 'pytest <path>', 'lint': 'ruff check <path>'}})

    def test_bad_or_missing_cache_never_blocks_discovery(self):
        initial = self.read()
        next(self.cache.glob('*.json')).write_text('broken')
        self.assertEqual(self.read(), initial)
        self.assertEqual(self.read(cache=self.repo / 'scratch'), {'status': 'discover'})
        self.assertFalse((self.repo / 'scratch').exists())
        self.assertEqual(self.read(cwd=self.root), {'status': 'discover'})
        (self.repo / 'package.json').write_text('invalid')
        self.assertEqual(self.read(), {'status': 'discover'})

    def test_notes_are_bounded_and_reject_results(self):
        stamp = self.read()['stamp']
        for notes in [{'passed': True}, {'rules': ['x' * 3000]}, {'checks': {'deploy': 'cmd'}},
                      {'runner': 'one\ntwo'}, {'rules': 'all'}]:
            self.assertEqual(self.read(stamp, notes), {'status': 'discover'})
        self.assertEqual(self.read()['verified'], {})
