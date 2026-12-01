"""Adversarial synthetic tests; NOT historical bibliography validation."""
import hashlib
import tempfile
import unittest
from pathlib import Path
import fitz
from linkage_guard import assess_versions

CANDIDATE={"title":"Transformer XL: A Test", "authors":["Alice Smith","Bob Jones"], "year":2020, "doi":"10.1234/x1"}
RAW={"title":"Transformer XL: A Test", "authors":["Alice Smith","Bob Jones"], "year":2020, "doi":"10.1234/x1"}
CITATION="Alice Smith and Bob Jones. Transformer XL: A Test. 2020. doi:10.1234/x1"

class GateTests(unittest.TestCase):
 def setUp(self):self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
 def make(self,label, has_ref, date_ok=True, hash_ok=True, raw=RAW):
  path=Path(self.tmp.name)/f'{label}.pdf'
  d=fitz.open();p=d.new_page();p.insert_text((30,50), "Research paper - References")
  if has_ref:p.insert_text((30,90),CITATION)
  d.save(str(path));d.close()
  digest=hashlib.sha256(path.read_bytes()).hexdigest()
  return {'version_id':label,'pdf_file':str(path),'pdf_sha256':digest if hash_ok else '',
          'public_date_evidence':'https://openreview.net/forum?id=test' if date_ok else '',
          'public_date':'2021-10-01T00:00:00Z' if label=='v1' else '2022-02-01T00:00:00Z',
          'reference_page':1 if has_ref else None,
          'raw_reference_text':CITATION if has_ref else None,'raw_reference_identity':raw if has_ref else None,
          'full_bibliography_checked':True}
 def test_red_same_title_wrong_authors_doi_fails(self):
  bad=dict(RAW,authors=['Someone Else'],doi='10.1234/different')
  status=assess_versions(CANDIDATE,[self.make('v1',True,raw=bad)])
  self.assertNotEqual(status['status'],'CONFIRMED_ORIGINAL_CITATION_LINK')
  self.assertFalse(status['candidate_bibliography_linkage_verified'])
 def test_red_later_revision_only(self):
  s=assess_versions(CANDIDATE,[self.make('v1',False),self.make('v2',True)])
  self.assertEqual(s['status'],'LATER_REVISION_ONLY')
  self.assertFalse(s['candidate_bibliography_linkage_verified_at_first_submission'])
 def test_red_no_hash_forces_unverified_version(self):
  s=assess_versions(CANDIDATE,[self.make('v1',True,hash_ok=False)])
  self.assertEqual(s['status'],'UNRETRIEVABLE_OR_UNVERIFIED')
  self.assertEqual(s['reason'],'UNVERIFIED_VERSION')
 def test_green_verified_older_control_not_excluded(self):
  s=assess_versions(CANDIDATE,[self.make('v1',True)])
  self.assertEqual(s['status'],'CONFIRMED_ORIGINAL_CITATION_LINK')
  self.assertTrue(s['candidate_bibliography_linkage_verified'])
  self.assertFalse(s['automatic_novelty_rejection'])
 def test_missing_public_date_evidence_refuses(self):
  s=assess_versions(CANDIDATE,[self.make('v1',True,date_ok=False)])
  self.assertEqual(s['status'],'UNRETRIEVABLE_OR_UNVERIFIED')
 def test_pdf_hash_tamper_fails(self):
  v=self.make('v1',True)
  with open(v['pdf_file'],'ab') as f:f.write(b'extra bytes')
  s=assess_versions(CANDIDATE,[v])
  self.assertEqual(s['status'],'UNRETRIEVABLE_OR_UNVERIFIED')
 def test_bibliography_text_not_really_present_fails(self):
  v=self.make('v1',False)
  v['reference_page']=1;v['raw_reference_text']=CITATION;v['raw_reference_identity']=RAW
  s=assess_versions(CANDIDATE,[v])
  self.assertNotEqual(s['status'],'CONFIRMED_ORIGINAL_CITATION_LINK')
 def test_no_identifier_remains_unverified(self):
  bad=dict(RAW);bad.pop('doi')
  s=assess_versions(CANDIDATE,[self.make('v1',True,raw=bad)])
  self.assertFalse(s['candidate_bibliography_linkage_verified'])
 def test_red_reversed_chronology_must_not_call_later_only(self):
  later=self.make('v2',False)
  early=self.make('v1',True)
  s=assess_versions(CANDIDATE,[later,early])
  self.assertEqual(s['status'],'UNRETRIEVABLE_OR_UNVERIFIED')
 def test_red_missing_earliest_version_must_not_confirm_initial(self):
  later=self.make('v2',True)
  s=assess_versions(CANDIDATE,[later])
  self.assertEqual(s['status'],'UNRETRIEVABLE_OR_UNVERIFIED')
 def test_no_versions_is_abstention(self):
  s=assess_versions(CANDIDATE,[])
  self.assertEqual(s['status'],'UNRETRIEVABLE_OR_UNVERIFIED')

if __name__=='__main__':unittest.main()
