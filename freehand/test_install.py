import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().with_name('install.py')
ROOT = SCRIPT.parents[1]
CATALOG = ROOT / '.claude-plugin/marketplace.json'


class Installer(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name) / 'freehand'
        self.skills = self.home / 'skills'

    def cli(self, *args, ok=True, script=SCRIPT):
        result = subprocess.run(
            [sys.executable, str(script), *args], cwd=self.home.parent,
            env={**os.environ, 'FREEHAND_HOME': str(self.home)},
            text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        )
        self.assertEqual(result.returncode == 0, ok, result.stdout)
        return result.stdout

    def test_default_installs_the_entire_catalog_and_preserves_relative_references(self):
        self.cli('--check', ok=False)
        self.assertFalse(self.home.exists())
        self.cli()
        self.cli('--check')
        paths = [ROOT / s for p in json.loads(CATALOG.read_text())['plugins'] for s in p.get('skills', [])]
        self.assertCountEqual(self.skills.glob('*/SKILL.md'), [self.skills / p.name / 'SKILL.md' for p in paths])
        for source in paths:
            self.assertEqual((self.skills / source.name).readlink(), source)
        self.assertTrue((self.skills / 'feature-recipe/../../foundations/setup/references/config.md').is_file())

    def test_selection_includes_dependencies_is_idempotent_and_repairs_missing_links(self):
        self.cli('factory')
        self.assertFalse((self.skills / 'plan-work').exists())
        for name in ['setup', 'better-code-review', 'feature-recipe']:
            self.assertTrue((self.skills / name).is_symlink())
        before = self.skills.stat().st_mtime_ns
        self.cli('factory')
        self.assertEqual(self.skills.stat().st_mtime_ns, before)
        self.cli('--check')
        link = self.skills / 'setup'
        link.unlink()
        self.cli('--check', ok=False)
        self.assertFalse(link.exists())
        self.cli('factory')
        self.assertTrue(link.is_symlink())

    def test_replacing_selection_keeps_shared_dependencies_and_unmanaged_links(self):
        self.cli('factory', 'journal')
        manual = self.skills / 'personal'
        manual.symlink_to(self.home / 'custom')
        self.assertTrue((self.skills / 'work-summary').is_symlink())
        self.cli('factory')
        self.cli('--check')
        self.assertFalse((self.skills / 'work-summary').is_symlink())
        self.assertTrue((self.skills / 'setup').is_symlink())
        self.assertEqual(manual.readlink(), self.home / 'custom')

    def test_unknown_plugin_and_collisions_fail_before_writing(self):
        self.cli('unknown', ok=False)
        self.assertFalse(self.home.exists())
        self.skills.mkdir(parents=True)
        foreign = self.skills / 'feature-recipe'
        foreign.symlink_to(self.home / 'missing')
        self.cli('factory', ok=False)
        self.assertEqual(list(self.skills.iterdir()), [foreign])
        self.assertEqual(foreign.readlink(), self.home / 'missing')
        foreign.unlink()
        foreign.mkdir()
        self.cli(ok=False)
        self.assertFalse(foreign.is_symlink())
        self.assertTrue(foreign.is_dir())

    def test_uninstall_keeps_unmanaged_and_replaced_entries(self):
        self.cli('quality')
        external = self.skills / 'external'
        external.symlink_to(ROOT / 'skills/foundations/setup')
        replaced = self.skills / 'setup'
        replaced.unlink()
        replaced.symlink_to(self.home / 'elsewhere')
        self.cli('--check', ok=False)
        self.cli('--uninstall')
        self.cli('--uninstall')
        self.assertCountEqual(self.skills.iterdir(), [external, replaced])
        self.assertEqual(replaced.readlink(), self.home / 'elsewhere')

    def test_update_prunes_a_removed_skill_even_if_its_link_is_broken(self):
        repo = self.home.parent / 'checkout'
        script = repo / 'freehand/install.py'
        script.parent.mkdir(parents=True)
        script.write_bytes(SCRIPT.read_bytes())
        catalog = repo / '.claude-plugin/marketplace.json'
        catalog.parent.mkdir()
        skill = repo / 'skills/sample/obsolete'
        skill.mkdir(parents=True)
        (skill / 'SKILL.md').touch()
        plugin = {'name': 'sample', 'skills': ['./skills/sample/obsolete']}
        catalog.write_text(json.dumps({'plugins': [plugin]}))
        self.cli('sample', script=script)
        skill.rename(skill.with_name('updated'))
        plugin['skills'] = ['./skills/sample/updated']
        catalog.write_text(json.dumps({'plugins': [plugin]}))
        self.cli('--check', script=script, ok=False)
        self.cli('sample', script=script)
        self.assertEqual(list(self.skills.iterdir()), [self.skills / 'updated'])


if __name__ == '__main__':
    unittest.main()
