"""Keep on-demand instructions reachable without duplicating them in skill entrypoints."""
import re
import unittest
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[1] / 'skills'
REFERENCES = {
    'factory/assembly-line': ('parallel', 'ui-review', 'straight-to-main', 'go-back', 'queue'),
    'factory/recipe-relay': ('parallel', 'ui-review'),
    'factory/open-restaurant': ('service-card', 'sub-issues'),
    'journal/week-summary': ('q4-brag', 'q4-sources'),
    'quality/better-code-review': ('smells',),
}


class OnDemand(unittest.TestCase):
    def test_references_are_linked_and_not_inlined(self):
        for skill, names in REFERENCES.items():
            entry = (SKILLS / skill / 'SKILL.md').read_text()
            for name in names:
                with self.subTest(skill=skill, reference=name):
                    target = f'./references/{name}.md'
                    self.assertIn(f'`{target}`', entry)
                    path = SKILLS / skill / target
                    body = path.read_text()
                    self.assertTrue(body.strip())
                    for paragraph in body.split('\n\n'):
                        if len(paragraph) > 180:
                            self.assertNotIn(paragraph, entry)
                    for link in re.findall(r'`(\.\.?/[^`\s]+\.(?:md|json|py))`', body):
                        self.assertTrue((path.parent / link).is_file(), f'{path.name}: {link}')
                    for script in re.findall(r'\$SKILL_DIR/(scripts/[\w.-]+\.py)', body):
                        self.assertTrue((SKILLS / skill / script).is_file(), script)

    def test_smell_catalog_and_q4_routes(self):
        review = SKILLS / 'quality/better-code-review'
        smells = (review / 'references/smells.md').read_text()
        self.assertEqual(len(re.findall(r'^- \*\*[^*]+\*\* — ', smells, re.M)), 12)
        weekly = SKILLS / 'journal/week-summary'
        self.assertIn('{BRAG_FILE}', (weekly / 'references/q4-brag.md').read_text())
        self.assertIn('{USER WILL FILL}', (weekly / 'references/q4-sources.md').read_text())
