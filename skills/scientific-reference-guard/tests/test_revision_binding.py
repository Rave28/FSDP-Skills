"""Public synthetic regressions: no protected manuscripts or receiver trials."""
import hashlib
import tempfile
import unittest
from pathlib import Path

import fitz
from linkage_guard import assess_versions


CANDIDATE = {"title": "An Exact Example", "authors": ["Alice Smith"],
             "year": 2020, "doi": "10.1234/x1"}
CITE = "Alice Smith. An Exact Example. 2020. doi:10.1234/x1"


class RevisionBindingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.counter = 0

    def version(self, label="v1", text=CITE, raw=CITE, identity=None,
                date="2021-01-01T00:00:00Z", **extra):
        self.counter += 1
        p = Path(self.tmp.name) / f"fixture-{self.counter}.pdf"
        with fitz.open() as d:
            page = d.new_page(width=1000, height=800)
            page.insert_text((30, 30), "References", fontsize=10)
            for k, line in enumerate(text.splitlines()):
                page.insert_text((30, 60 + k * 20), line, fontsize=10)
            d.save(str(p))
        return {"version_id": label, "pdf_file": str(p),
                "pdf_sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
                "public_date_evidence": "https://example.org/synthetic-history",
                "public_date": date, "reference_page": 1 if raw else None,
                "raw_reference_text": raw,
                "raw_reference_identity": dict(CANDIDATE) if identity is None else identity,
                "full_bibliography_checked": True, **extra}

    def abstains(self, versions, candidate=CANDIDATE, **kw):
        r = assess_versions(candidate, versions, **kw)
        self.assertEqual(r["status"], "UNRETRIEVABLE_OR_UNVERIFIED")
        self.assertFalse(r["candidate_bibliography_linkage_verified"])
        self.assertFalse(r["automatic_novelty_rejection"])
        return r

    def test_doi_prefix_is_not_identity(self):
        t = CITE.replace("/x1", "/x10")
        self.abstains([self.version(text=t, raw=t)])

    def test_raw_span_cannot_end_inside_identifier(self):
        t = CITE.replace("/x1", "/x10")
        self.abstains([self.version(text=t, raw=CITE)])

    def test_identifier_punctuation_is_not_erased(self):
        t = CITE.replace("/x1", "/x-1")
        self.abstains([self.version(text=t, raw=t)])

    def test_different_full_author_same_surname_is_not_exact_identity(self):
        t = CITE.replace("Alice", "Adam")
        self.abstains([self.version(text=t, raw=t, identity=dict(CANDIDATE, authors=["Adam Smith"]))])

    def test_identifier_hit_with_alternate_title_blocks_negative(self):
        self.abstains([self.version(text="Alice Smith. Another Title. 2020. doi:10.1234/x1", raw=None)])

    def test_multiple_distinct_dois_in_claimed_entry_are_ambiguous(self):
        t = CITE + "\nBob Jones. Other Work. 2020. doi:10.1234/other"
        self.abstains([self.version(text=t, raw=t)])

    def test_malformed_candidate_does_not_raise(self):
        for c in [None, {}, dict(CANDIDATE, year="bad"), dict(CANDIDATE, authors="Alice Smith"),
                  dict(CANDIDATE, title="...")]:
            with self.subTest(candidate=c):
                self.abstains([self.version()], candidate=c)

    def test_malformed_version_does_not_raise(self):
        for v in [None, {}, self.version(raw=7), self.version(reference_page=True),
                  self.version(pdf_file=[]), self.version(raw_reference_identity={"title":"x", "authors":[], "year":2020})]:
            with self.subTest(version_type=type(v).__name__):
                self.abstains([v])

    def test_duplicate_version_labels_rejected(self):
        self.abstains([self.version(), self.version(date="2022-01-01T00:00:00Z")])

    def test_missing_numbered_revision_not_called_later_only(self):
        self.abstains([self.version(text="Other work", raw=None), self.version(label="v3", date="2023-01-01T00:00:00Z")])

    def test_cross_manuscript_version_mix_rejected(self):
        self.abstains([self.version(target_id="manuscript-A"),
                      self.version(label="v2", date="2022-01-01T00:00:00Z", target_id="manuscript-B")],
                     expected_target_id="manuscript-A")

    def test_expected_target_requires_all_version_metadata(self):
        self.abstains([self.version()], expected_target_id="manuscript-A")

    def test_positive_is_bound_but_not_independently_authenticated(self):
        r = assess_versions(CANDIDATE, [self.version(target_id="manuscript-A")], expected_target_id="manuscript-A")
        self.assertEqual(r["status"], "CONFIRMED_ORIGINAL_CITATION_LINK")
        self.assertTrue(r["declared_target_binding_matched"])
        self.assertFalse(r["historical_version_provenance_independently_verified"])
        self.assertFalse(r["automatic_novelty_rejection"])
        self.assertFalse(r["certified_priority"])

    def test_legacy_valid_positive_retains_conditional_status(self):
        r = assess_versions(CANDIDATE, [self.version()])
        self.assertEqual(r["status"], "CONFIRMED_ORIGINAL_CITATION_LINK")
        self.assertFalse(r["declared_target_binding_matched"])
        self.assertFalse(r["historical_version_provenance_independently_verified"])

    def test_ambiguous_doi_terminal_punctuation_is_not_absence(self):
        self.abstains([self.version(text="Another Title. doi:10.1234/x1.", raw=None)])

    def test_cross_entry_numbered_span_is_not_a_single_reference(self):
        t = "[1] Alice Smith. An Exact Example. 2020.\n[2] Other work. doi:10.1234/x1"
        self.abstains([self.version(text=t, raw=t)])

    def test_name_spacing_is_not_erased_for_identity(self):
        c = dict(CANDIDATE, authors=["Ann A"])
        t = CITE.replace("Alice Smith", "Anna")
        self.abstains([self.version(text=t, raw=t, identity=dict(c, authors=["Anna"]))], candidate=c)

    def test_shared_arxiv_id_does_not_excuse_conflicting_visible_doi(self):
        c = dict(CANDIDATE, arxiv_id="2010.12345v1")
        raw = dict(c); raw.pop("doi")
        t = CITE.replace("/x1", "/x10") + " arXiv:2010.12345v1"
        self.abstains([self.version(text=t, raw=t, identity=raw)], candidate=c)

    def test_arxiv_revision_mismatch_is_not_absence(self):
        c = dict(CANDIDATE, arxiv_id="2010.12345v1"); c.pop("doi")
        self.abstains([self.version(text="Another Title. arXiv:2010.12345v2", raw=None)], candidate=c)

    def test_arxiv_exact_revision_positive(self):
        c = dict(CANDIDATE, arxiv_id="2010.12345v1"); c.pop("doi")
        t = CITE.split("doi:")[0] + "arXiv:2010.12345v1"
        r = assess_versions(c, [self.version(text=t, raw=t, identity=c)])
        self.assertEqual(r["status"], "CONFIRMED_ORIGINAL_CITATION_LINK")
        self.assertFalse(r["historical_version_provenance_independently_verified"])

    def test_absence_is_only_exact_search_not_prior_art(self):
        r = assess_versions(CANDIDATE, [self.version(text="Other Work", raw=None)])
        self.assertEqual(r["status"], "NOT_FOUND_AFTER_EXHAUSTIVE_VERSION_CHECK")
        self.assertEqual(r["absence_scope"], "EXACT_TITLE_AND_IDENTIFIER_IN_SUPPLIED_PDFS_ONLY")
        self.assertFalse(r["certified_priority"])


if __name__ == "__main__":
    unittest.main()
