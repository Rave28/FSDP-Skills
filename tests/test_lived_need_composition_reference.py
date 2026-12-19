"""Static contract for the lived-need composition reference.

Checks presence and cross-references only; this is not a behavioral routing
measurement and establishes no method benefit.
"""
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
REF = ROOT / "skills/fsdp-creativity-first/references/lived-need-composition.md"


class LivedNeedCompositionReferenceTests(unittest.TestCase):
    def test_reference_covers_residual_moves(self):
        text = REF.read_text(encoding="utf-8")
        for marker in [
            "Situated need before sector",
            "Diversity audit, not sector count",
            "empty slot",
            "Anti-lock-in review",
            "Originality claims, typed and staged",
            "6+6=12",
            "18>12",
            "not a validated need",
        ]:
            self.assertIn(marker, text)

    def test_pointers_from_owner_skills(self):
        expectations = {
            "skills/fsdp-creativity-first/SKILL.md": "lived-need-composition.md",
            "skills/gap-to-innovation/SKILL.md": "explicit empty slot",
            "skills/source-mining-and-transfer/SKILL.md": "complementary set of relations",
            "skills/entrepreneurial-product-discovery/SKILL.md": "two rival hypotheses",
            "skills/be-creative/SKILL.md": "lived-need-composition.md",
        }
        for rel, marker in expectations.items():
            self.assertIn(marker, (ROOT / rel).read_text(encoding="utf-8"), rel)

    def test_no_uplift_claim(self):
        text = REF.read_text(encoding="utf-8")
        self.assertIn("not a mandatory workshop", text)
        self.assertIn("evidence\nthat the method improves outcomes", text)
        self.assertNotIn("proven to improve", text)


if __name__ == "__main__":
    unittest.main()
