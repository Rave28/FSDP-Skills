"""Static routing and CI-coverage contracts for the Skill library.

Guards three regressions found in review of PR #181/#182:
- descriptions must stay within the 1024-character portable limit;
- Skill references inside descriptions must use the real hyphenated names
  (underscore forms do not match a literal name search);
- every Skill shipping tests must be exercised by CI, so a new suite cannot
  silently sit outside the workflow. The one exclusion is owner-scope:
  scientific-reference-guard is excluded from development/validation by
  AGENTS.md (RM1 owner scope), so its suites are intentionally not run.

Static checks only: they do not measure model routing behaviour.
"""
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SKILLS = {p.name for p in (ROOT / 'skills').iterdir() if p.is_dir()}
CI_EXCLUDED = {'scientific-reference-guard'}  # RM1 owner scope, see AGENTS.md


def description(name):
    text = (ROOT / 'skills' / name / 'SKILL.md').read_text(encoding='utf-8')
    match = re.search(r"^description:\s*'(.*)'\s*$", text, re.M)
    if match:
        return match.group(1).replace("''", "'")
    match = re.search(r'^description:\s*(.+)$', text, re.M)
    return match.group(1).strip() if match else ''


class RoutingContracts(unittest.TestCase):
    def test_descriptions_within_portable_limit(self):
        for name in sorted(SKILLS):
            with self.subTest(skill=name):
                self.assertLessEqual(len(description(name)), 1024)

    def test_no_underscore_skill_references_in_descriptions(self):
        for name in sorted(SKILLS):
            for token in set(re.findall(r'[a-z]+(?:_[a-z]+)+', description(name))):
                with self.subTest(skill=name, token=token):
                    self.assertNotIn(token.replace('_', '-'), SKILLS,
                                     f'use hyphenated name {token.replace("_", "-")}')

    def test_composes_with_references_exist(self):
        for name in sorted(SKILLS):
            text = (ROOT / 'skills' / name / 'SKILL.md').read_text(encoding='utf-8')
            section = re.search(r'^## Composes with\s*$(.*?)(?=^## |\Z)', text, re.M | re.S)
            if not section:
                continue
            for ref in re.findall(r'`([a-z0-9]+(?:-[a-z0-9]+)+)`', section.group(1)):
                with self.subTest(skill=name, ref=ref):
                    self.assertIn(ref, SKILLS)

    def test_every_skill_test_suite_runs_in_ci(self):
        workflow = (ROOT / '.github/workflows/validate.yml').read_text(encoding='utf-8')
        for name in sorted(SKILLS - CI_EXCLUDED):
            skill = ROOT / 'skills' / name
            suites = list(skill.glob('tests/test_*.py')) + list(skill.glob('scripts/test_*.py'))
            if suites:
                with self.subTest(skill=name):
                    self.assertIn(name, workflow,
                                  f'{name} ships tests but is not exercised by validate.yml')


if __name__ == '__main__':
    unittest.main()
