"""Static routing-probe contract for the lived-need / speculative-system sections.

These probes check that the vocabulary a plain-language request would use is
present in the owning Skill's description (the activation guidance), and that
each section keeps an explicit nontrigger. They are static text checks: they
do not measure model routing behaviour or method benefit.
"""
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


def description(name):
    text = (ROOT / 'skills' / name / 'SKILL.md').read_text(encoding='utf-8')
    match = re.search(r"^description:\s*'(.*)'\s*$", text, re.M | re.S)
    assert match, name
    return match.group(1).replace("''", "'").lower()


def body(name):
    return (ROOT / 'skills' / name / 'SKILL.md').read_text(encoding='utf-8').lower()


# (plain-language probe, expected owner, vocabulary the description must carry)
POSITIVE = [
    ("imagine a future scene and extract the functions a new system needs",
     'fsdp-creativity-first', ['lived-need', 'future-scene']),
    ("find unmet needs in people's daily routines before building a product",
     'entrepreneurial-product-discovery', ['lived-need', 'quality-of-life']),
    ("brainstorm a speculative future scene for a story or concept",
     'be-creative', ['future scene']),
    ("this multi-part system fails when components interact; find the weak interface",
     'gap-to-innovation', ['interface ledger']),
    ("search other fields for a mechanism that fits this unmet function, and vice versa",
     'source-mining-and-transfer', ['two-way function-and-need']),
]

# (probe that must not pull the section in, owner, nontrigger text that must remain)
NEGATIVE = [
    ("prove this theorem", 'fsdp-creativity-first', 'theorem proving'),
    ("look up a fact", 'be-creative', 'factual'),
    ("run a routine citation lookup", 'source-mining-and-transfer', 'routine citation lookup'),
    ("size the total market", 'entrepreneurial-product-discovery', 'market sizing alone'),
    ("generic brainstorming with no target system", 'gap-to-innovation', 'not generic ideation'),
]


class LivedNeedRoutingProbes(unittest.TestCase):
    def test_positive_probe_vocabulary_in_descriptions(self):
        for probe, owner, terms in POSITIVE:
            with self.subTest(probe=probe, owner=owner):
                desc = description(owner)
                for term in terms:
                    self.assertIn(term, desc)

    def test_negative_probes_keep_explicit_nontriggers(self):
        for probe, owner, phrase in NEGATIVE:
            with self.subTest(probe=probe, owner=owner):
                self.assertIn(phrase, description(owner) + body(owner))

    def test_named_handoffs_present(self):
        self.assertIn('human-centered-service-architecture', body('fsdp-creativity-first'))
        self.assertIn('collective-constraint-feasibility', body('fsdp-creativity-first'))
        self.assertIn('human-centered-service-architecture', body('entrepreneurial-product-discovery'))
        self.assertIn('collective-constraint-feasibility', body('gap-to-innovation'))
        self.assertIn('entrepreneurial-product-discovery', body('source-mining-and-transfer'))

    def test_descriptions_within_portable_limit(self):
        for _, owner, _ in POSITIVE:
            with self.subTest(owner=owner):
                self.assertLessEqual(len(description(owner)), 1024)


if __name__ == '__main__':
    unittest.main()
