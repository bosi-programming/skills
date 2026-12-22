"""Keep the inline stages complete and short as the factory catalog evolves."""
import json
import unittest
from pathlib import Path

FACTORY = Path(__file__).resolve().parents[1] / 'skills' / 'factory'


class AssemblyLineLite(unittest.TestCase):
    def test_each_catalog_stage_has_one_inline_definition_of_at_most_two_lines(self):
        catalog = json.loads((FACTORY / 'assembly-line/references/catalog.json').read_text())
        skill = (FACTORY / 'assembly-line-lite/SKILL.md').read_text()
        definitions = skill.split('## Stages\n', 1)[1].strip().split('\n- ')
        names = []
        for definition in definitions:
            name, body = definition.removeprefix('- ').split(' — ', 1)
            self.assertRegex(name, r'^`[a-z0-9-]+`$')
            self.assertTrue(body.strip(), name)
            self.assertLessEqual(len(body.splitlines()), 2, name)
            names.append(name.strip('`'))
        self.assertCountEqual(names, catalog['stages'])

    def test_no_other_skill_entrypoints(self):
        skill = (FACTORY / 'assembly-line-lite/SKILL.md').read_text()
        self.assertNotIn('/SKILL.md', skill)
