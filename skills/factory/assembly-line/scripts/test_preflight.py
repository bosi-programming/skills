import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name('preflight.py').resolve()
TEMPLATE = SCRIPT.parents[2] / 'feature-recipe/references/recipe-card-template.md'
CARD = TEMPLATE.read_text().split('```markdown\n', 1)[1].split('```', 1)[0]


class Preflight(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.home = self.root / 'home'
        self.repo = self.root / 'repo'
        self.repo.mkdir()
        self.card = self.root / 'work.md'
        self.card.write_text(CARD)
        self.env = {key: value for key, value in os.environ.items() if not key.startswith('GIT_')}
        self.env['HOME'] = str(self.home)

    def dispatch(self, stage, *args):
        before = self.card.read_bytes()
        output = subprocess.check_output([sys.executable, SCRIPT, stage, self.card, *args],
                                         cwd=self.repo, env=self.env)
        self.assertEqual(before, self.card.read_bytes())
        return json.loads(output)

    def test_empty_template_and_comments(self):
        self.assertEqual(self.dispatch('follow-ups'), {'action': 'inline', 'ignored': [], 'fixed': []})
        self.card.write_text(CARD.replace('## Quality Gate Results', '''## Quality Gate Results
<!--
- Judgement call — ignored
-->
- `Not verified:` missing dependencies
- Scope creep: none.
- Passed: lint'''))
        self.assertEqual(self.dispatch('follow-ups')['action'], 'inline')

    def test_preserves_person_only_items(self):
        self.card.write_text(CARD.replace('## Open Questions', '''## Open Questions
- q1 — plan: Still open? — answer:
- q2 — plan: Answered?
  answer: yes
- q3 — follow-ups: Own stop?
- q1 — plan: Duplicate?''').replace('## Decisions', '''## Decisions
- unattended: follow-ups blocked
- unattended: choice
unattended: another'''))
        self.assertEqual(self.dispatch('follow-ups')['ignored'], ['open-question q1', 'unattended decisions'])

    def test_quality_candidate_keeps_worker(self):
        for finding in ['- **Judgement call** — a', '  * `Scope creep` — b', '- a — LOW — b',
                        '- **medium** — a', '- a — moderate', '- a — minor — b']:
            with self.subTest(finding=finding):
                self.card.write_text(CARD.replace('## Quality Gate Results', '## Quality Gate Results\n' + finding))
                self.assertEqual(self.dispatch('follow-ups')['action'], 'run')

    def test_fixed_items_do_not_start_another_worker(self):
        finding = 'Judgement call — app.py:10 — name'
        saved = f'- quality-gate {finding} — fixed — abcdef7'
        self.card.write_text(CARD.replace('## Quality Gate Results', f'## Quality Gate Results\n- {finding}')
                             .replace('## Follow-ups', '## Follow-ups\n' + saved))
        self.assertEqual(self.dispatch('follow-ups')['fixed'], [saved])
        self.card.write_text(self.card.read_text().replace('fixed —', 'ignored —'))
        self.assertEqual(self.dispatch('follow-ups')['action'], 'run')

    def test_bad_card_never_inlines(self):
        for body in ['no frontmatter', '---\ntask: x\n---', CARD + '\n## Decisions\n', CARD + '<!--']:
            self.card.write_text(body)
            self.assertEqual(self.dispatch('follow-ups')['action'], 'run')

    def test_docs_only_explicit_none_with_per_key_precedence(self):
        def settings(root, front):
            path = root / '.bosi-skills/feature-recipe.md'
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(f'---\n{front}\n---\n## Guidance\ndocsDestination: none\n')
        self.assertEqual(self.dispatch('code-docs')['action'], 'run')
        settings(self.home, 'docsDestination: "none" # no docs')
        settings(self.repo, 'runWorkSummary: false')
        self.assertEqual(self.dispatch('code-docs')['action'], 'run')
        self.card.write_text(CARD.replace('phasesCompleted: []', "phasesCompleted: ['prepare-pr']"))
        self.assertEqual(self.dispatch('code-docs')['action'], 'inline')
        for value in ["''", 'None', 'docs', 'none-other']:
            settings(self.repo, 'docsDestination: ' + value)
            self.assertEqual(self.dispatch('code-docs')['action'], 'run')
        settings(self.repo, "docsDestination: 'none'")
        self.assertEqual(self.dispatch('code-docs')['action'], 'inline')

    def git(self, *args):
        return subprocess.check_output(['git', '-c', 'user.name=Test', '-c', 'user.email=test@example.org',
                                        *args], cwd=self.repo, env=self.env, text=True).strip()

    def commit(self, name):
        (self.repo / name).write_text('content')
        self.git('add', name)
        self.git('commit', '-qm', 'test')
        return self.git('rev-parse', 'HEAD')

    def test_refactor_uses_saved_base_and_checks_both_sides_of_renames(self):
        self.git('init', '-q', '-b', 'main')
        base = self.commit('app.py')
        self.git('update-ref', 'refs/remotes/origin/HEAD', base)
        self.assertEqual(self.dispatch('refactor')['action'], 'run')
        head = self.commit('app.test.ts')
        self.assertEqual(self.dispatch('refactor'), {'action': 'inline', 'paths': ['app.test.ts'], 'head': head})
        self.git('mv', 'app.py', 'test_app.py')
        self.assertEqual(self.dispatch('refactor')['action'], 'run')
        self.git('commit', '-qm', 'rename')
        self.assertEqual(self.dispatch('refactor')['action'], 'run')
        head = self.git('rev-parse', 'HEAD')
        self.card.write_text(CARD.replace('## Refactor', '## Refactor\nrefactor-base: ' + head))
        self.assertEqual(self.dispatch('refactor', '--base', base)['paths'], [])
        self.commit('README.md')
        self.assertEqual(self.dispatch('refactor')['action'], 'inline')
        self.commit('unknown.file')
        self.assertEqual(self.dispatch('refactor')['action'], 'run')

    def test_refactor_invalid_saved_base_does_not_fall_back(self):
        self.git('init', '-q', '-b', 'main')
        base = self.commit('app.py')
        self.commit('notes.md')
        self.card.write_text(CARD.replace('## Refactor', '## Refactor\nrefactor-base: invalid'))
        self.assertEqual(self.dispatch('refactor', '--base', base)['action'], 'run')
