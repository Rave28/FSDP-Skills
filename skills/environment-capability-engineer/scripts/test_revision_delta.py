import unittest
from resource_resolution import sha,digest
from revision_delta import compare_maps

class RevisionDeltaTests(unittest.TestCase):
    def setUp(self):
        self.ref={'SKILL.md':sha(b'guide'),'scripts/run.py':sha(b'run'),'scripts/dep.py':sha(b'dep'),'assets/icon.svg':sha(b'a')}
        self.actual=dict(self.ref)
    def compare(self,ui=False,provider=False):
        return compare_maps(self.ref,self.actual,ignore_icon=ui,requires_provider_identity=provider,expected_reference_sha256=digest(self.ref))
    def test_exact(self): self.assertEqual(self.compare()['classification'],'EXACT_BYTES')
    def test_icon_requires_explicit_exclusion(self):
        self.actual['assets/icon.svg']=sha(b'b');self.assertEqual(self.compare()['classification'],'MATERIAL_DELTA')
        self.assertEqual(self.compare(True)['classification'],'PRESENTATION_ONLY_REVIEW')
    def test_source_sensitive(self):
        self.actual['assets/icon.svg']=sha(b'b');self.assertEqual(self.compare(True,True)['classification'],'MATERIAL_DELTA')
    def test_missing_dependency(self):
        del self.actual['scripts/dep.py'];self.assertEqual(self.compare(True)['missing'],['scripts/dep.py']);self.assertEqual(self.compare(True)['classification'],'MATERIAL_DELTA')
    def test_extra_shadow(self):
        self.actual['scripts/shadow.py']=sha(b'bad');self.assertEqual(self.compare(True)['classification'],'MATERIAL_DELTA')
    def test_same_version_different_code(self):
        self.actual['scripts/run.py']=sha(b'changed');self.assertEqual(self.compare(True)['changed'],['scripts/run.py']);self.assertEqual(self.compare(True)['classification'],'MATERIAL_DELTA')
    def test_no_execution_or_authority(self):
        result=self.compare();self.assertEqual(result['execution'],'NOT_RUN');self.assertEqual(result['authority'],'NOT_GRANTED')
    def test_wrong_pin(self):
        with self.assertRaises(ValueError):compare_maps(self.ref,self.actual,expected_reference_sha256='0'*64)
    def test_unknown_paths_invalid(self):
        self.actual['../bad']=sha(b'bad');self.assertRaises(ValueError,self.compare)
    def test_missing_icon_review_only(self):
        del self.actual['assets/icon.svg'];r=self.compare(True);self.assertEqual(r['classification'],'PRESENTATION_ONLY_REVIEW');self.assertFalse(r['execution_ready'])
    def test_absent_entrypoint_invalid(self):
        del self.ref['SKILL.md'];self.assertRaises(ValueError,self.compare)
