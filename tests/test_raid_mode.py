"""Static RAID integration checks. Not a behavioral or investment-validity test."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
OWNER = ROOT / "skills" / "entrepreneurial-product-discovery"


class RaidModeTests(unittest.TestCase):
    def setUp(self):
        self.skill = (OWNER / "SKILL.md").read_text()
        self.loop = (OWNER / "references/recursive-adversarial-discovery.md").read_text()
        self.gates = (OWNER / "references/adversarial-investment-gates.md").read_text()

    def test_narrow_trigger_and_nontriggers(self):
        description = self.skill.split("---", 2)[1]
        self.assertIn("recursive adversarial investment discovery (RAID, دراسة جدوى عدائية)", description)
        for term in ("market sizing alone", "generic business brainstorming"):
            self.assertIn(term, description)
        for term in ("one-off offer test", "risk-only premortem", "pure scientific inquiry"):
            self.assertIn(term, self.skill)

    def test_reference_closure_and_standalone_fallback(self):
        for name in ("recursive-adversarial-discovery.md", "adversarial-investment-gates.md"):
            self.assertIn(f"references/{name}", self.skill)
            self.assertTrue((OWNER / "references" / name).is_file())
        self.assertIn("No copy, installation, or required dependency", self.loop)
        self.assertIn("independently available and authorized", self.loop)
        self.assertIn("Neither is a required stack", self.loop)

    def test_failure_and_evidence_boundaries(self):
        for phrase in ("refuted", "unknown", "unsupported extrapolation", "strongest cheap incumbent",
                       "shared resources", "Stop the entire loop", "Do not promise success"):
            self.assertIn(phrase, self.loop)
        for phrase in ("Hard gates are conjunctive", "unknown cannot pass", "DRY_LAB_PASS",
                       "FIELD_VALIDATED", "INVESTMENT_READY", "single paid pilot alone"):
            self.assertIn(phrase, self.gates)

    def test_timing_value_guard(self):
        self.assertIn("cannot alone refute acceleration value", self.gates)
        self.assertIn("never count the same principal twice", self.gates)

    def test_original_contracts_still_routed(self):
        for phrase in ("scripts/offers.py", "scripts/order_admission.py",
                       "scripts/acceptance_contract.py", "byte-identical pinned validator",
                       "Retain unresolved required orders"):
            self.assertIn(phrase, self.skill)
        self.assertIn("not a new parallel acceptance schema", self.gates)


if __name__ == "__main__":
    unittest.main()
