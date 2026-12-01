import unittest,tempfile,zipfile,hashlib,copy
from pathlib import Path
from resource_resolution import resolve

def h(b):return hashlib.sha256(b).hexdigest()
class ResourceResolution(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.addCleanup(self.t.cleanup);self.root=Path(self.t.name);self.d=self.root/'mounted';self.d.mkdir();(self.d/'run.py').write_bytes(b'old');(self.d/'dep.py').write_bytes(b'dep')
  self.files={'run.py':h(b'new'),'dep.py':h(b'dep')};self.r={'operation':'compute','contract_id':'compute-v2','revisions':[{'revision':'2','entrypoint':'run.py','files':self.files}]}
  self.c=[{'id':'mounted','kind':'directory','root':'workspace','path':'mounted'},{'id':'archive','kind':'zip','root':'workspace','path':'skill.zip','prefix':'skill'}];self.roots={'workspace':self.root}
  self.archive()
 def archive(self,extra=None):
  with zipfile.ZipFile(self.root/'skill.zip','w') as z:
   z.writestr('skill/run.py',b'new');z.writestr('skill/dep.py',b'dep')
   if extra:z.writestr(*extra)
 def runit(self):return resolve(self.r,self.c,self.roots)
 def test_old_mount_selects_exact_archive(self):
  a=self.runit();self.assertEqual(a['status'],'MATCHED_LOCAL_CANDIDATE');self.assertEqual([x['id'] for x in a['matches']],['archive']);self.assertEqual(a['authority'],'NOT_GRANTED')
 def test_exact_mount(self):
  (self.d/'run.py').write_bytes(b'new');self.assertEqual([x['id'] for x in self.runit()['matches']],['mounted','archive'])
 def test_missing_dependency(self):
  (self.d/'run.py').write_bytes(b'new');(self.d/'dep.py').unlink();self.assertEqual([x['id'] for x in self.runit()['matches']],['archive'])
 def test_archive_extra_file(self):
  self.archive(('skill/shadow.py',b'x'));self.assertEqual(self.runit()['status'],'NO_MATCH')
 def test_archive_traversal(self):
  self.archive(('skill/../evil',b'x'));self.assertEqual(self.runit()['status'],'NO_MATCH')
 def test_directory_symlink(self):
  (self.d/'run.py').unlink();(self.root/'external').write_bytes(b'new');(self.d/'run.py').symlink_to(self.root/'external');self.assertEqual([x['id'] for x in self.runit()['matches']],['archive'])
 def test_escape_root(self):
  self.c[1]['path']='../skill.zip';self.assertEqual(self.runit()['status'],'NO_MATCH')
 def test_missing_archive(self):
  (self.root/'skill.zip').unlink();self.assertEqual(self.runit()['status'],'NO_MATCH')
 def test_duplicate_revision_invalid(self):
  self.r['revisions'].append(copy.deepcopy(self.r['revisions'][0]));self.assertRaises(ValueError,self.runit)
 def test_contract_empty_invalid(self):
  self.r['revisions']=[];self.assertRaises(ValueError,self.runit)
 def test_equivalent_revision_candidates_select_first(self):
  (self.d/'run.py').write_bytes(b'new');a=self.runit();self.assertEqual(a['selection'],'ONE_ADMITTED_REVISION');self.assertEqual(a['selected']['id'],'mounted')
 def test_multiple_revisions_require_consumer_choice(self):
  self.r['revisions'].append({'revision':'1','entrypoint':'run.py','files':{'run.py':h(b'old'),'dep.py':h(b'dep')}});a=self.runit();self.assertEqual(a['selection'],'MULTIPLE_ADMITTED_REVISIONS_REVIEW');self.assertIsNone(a['selected'])
 def test_no_match_no_execution(self):
  (self.root/'skill.zip').unlink();a=self.runit();self.assertEqual(a['selection'],'NO_LOCAL_MATCH');self.assertIsNone(a['selected']);self.assertEqual(a['execution'],'NOT_RUN')
