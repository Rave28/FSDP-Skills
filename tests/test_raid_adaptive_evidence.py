"""Static two-owner composition checks; no native routing or commercial claims."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1] / 'skills'
RAID = ROOT / 'entrepreneurial-product-discovery'
VEILLE = ROOT / 'analyse-veille-strategique'

class AdaptiveEvidenceContract(unittest.TestCase):
    def test_raid_optional(self):
        skill = (RAID / 'SKILL.md').read_text()
        ref = (RAID / 'references/adaptive-evidence-selection.md').read_text()
        self.assertIn('references/adaptive-evidence-selection.md', skill)
        for phrase in ('Direct reasoning remains sufficient', 'not investment authorization'):
            self.assertIn(phrase, skill)
        for phrase in ('may be absent', 'derive directly', 'No installation', 'not a new solver or acceptance schema'):
            self.assertIn(phrase, ref)

    def test_gates_and_tradeoffs(self):
        ref = (RAID / 'references/adaptive-evidence-selection.md').read_text()
        for phrase in ('unknown required gate is not', 'Hard', 'missing/noisy data', 'fixed order with outcome-dependent skipping',
                       'qualitative dominance', 'preserve', 'Reopen affected gates only'):
            self.assertIn(phrase.casefold(), ref.casefold())
        self.assertIn('Hard gates are conjunctive', (RAID / 'references/adversarial-investment-gates.md').read_text())

    def test_veille_independent_owner(self):
        skill = (VEILLE / 'SKILL.md').read_text()
        for phrase in ('references/composed-value.md', 'composed_value.py', 'No mandatory dependency', 'If the other Skill is absent'):
            self.assertIn(phrase, skill)
        self.assertTrue((VEILLE / 'scripts/composed_value.py').exists())
        self.assertFalse((RAID / 'scripts/composed_value.py').exists())

    def test_comparator_scope(self):
        ref = (VEILLE / 'references/composed-value.md').read_text()
        for phrase in ('best_fixed_subsequence', 'no skipping', 'Reversed necessary preparation orders',
                       'not evidence of behavioral uplift'):
            self.assertIn(phrase, ref)
