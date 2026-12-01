import unittest,copy,json,sys,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from curriculum_delivery import plan
EX=ROOT/'examples/revision-contrast'
class TestRevisionContrast(unittest.TestCase):
 def setUp(self):self.d=json.loads((EX/'course.json').read_text())
 def test_prior_skips_only_foundation(self):
  r=plan(self.d);self.assertEqual(r['status'],'PLANNED_COMMON_PAIR');self.assertEqual([x['id'] for x in r['routes']['prior-confirmed-en']['activities']],['bridge-text','REV-A-text','REV-B-text']);self.assertEqual([x['id'] for x in r['routes']['novice-en']['activities']],['foundation-text','bridge-text','REV-A-text','REV-B-text'])
 def test_removed_prior_evidence_restores_full_route(self):
  for q in self.d['routes']:q['entry']={}
  r=plan(self.d);self.assertTrue(all(q['activities'][0]['id']=='foundation-text' for q in r['routes'].values()))
 def test_exposure_in_one_locale_affects_common_pair(self):
  self.d['routes'][2]['exposed']=['REV-A'];r=plan(self.d);self.assertEqual((r['immediate_family'],r['delayed_family']),('REV-B','REV-C'))
 def test_no_common_pair_if_two_exposed(self):
  self.d['routes'][0]['exposed']=['REV-A','REV-B'];self.assertEqual(plan(self.d)['status'],'NO_COMMON_PAIR_IN_MENU')
 def test_delayed_not_measured(self):
  r=plan(self.d);self.assertIn('not demonstrated learning',r['limits']);self.assertTrue(all(q['activities'][-1]['start']-q['activities'][-2]['end']>=10080 for q in r['routes'].values()))
 def test_actual_materials_and_keys_separate(self):
  r=plan(self.d)
  for k,q in r['routes'].items():
   lang=k.rsplit('-',1)[-1]
   for a in q['activities']:
    for p in a['materials']:
     p=EX/p.replace('{locale}',lang);self.assertTrue(p.is_file());self.assertNotIn('instructor',p.relative_to(EX).parts)
  self.assertTrue((EX/'instructor/KEY_AND_RUN_SHEET.md').is_file())
 def test_localized_fixture_same(self):
  for f in ('REV-A','REV-B','REV-C'):
   rows=lambda lang:re.search(r'```csv\n(.*?)\n```',(EX/f'assessment/{f}-{lang}.md').read_text(),re.S)[1]
   self.assertEqual(rows('en'),rows('ar'))
 def test_expected_subtotals_independent_replay(self):
  # Independent small interpretation of the example's declared complete-record contract.
  def evaluate(f,t):
   raw=re.search(r'```csv\n(.*?)\n```',(EX/f'assessment/{f}-en.md').read_text(),re.S)[1].splitlines();by={}
   for line in raw:
    key,rev,known,event,value=line.split(',');by.setdefault(key,{});rev=int(rev)
    if int(known)<=t:by[key].setdefault(rev,set()).add((event,value))
   total=0;complete=True
   for key,versions in by.items():
    if not versions or set(versions)!=set(range(1,max(versions)+1)) or any(len(x)!=1 for x in versions.values()):complete=False;continue
    event,value=next(iter(versions[max(versions)]))
    if value=='RETRACT':complete=False;continue
    if 0<=int(event)<10:total+=int(value)
   return total,complete
  for f,e in [('REV-A',[(0,False),(9,True)]),('REV-B',[(6,True),(0,False)]),('REV-C',[(4,False),(5,False)])]:self.assertEqual([evaluate(f,t) for t in (5,10)],e)
if __name__=='__main__':unittest.main()
