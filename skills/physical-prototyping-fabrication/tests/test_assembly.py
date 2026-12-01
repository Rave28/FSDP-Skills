import copy,json,sys,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'scripts'))
from assembly import run
D=json.loads((R/'examples/card-stand.json').read_text())
class TestAssembly(unittest.TestCase):
 def test_construct(self): self.assertEqual(run(D)['assembly']['operations'],['slide-card','snap-cover'])
 def test_repair(self): self.assertEqual(run(D)['service_roundtrip']['operations'],['release-cover','withdraw-card','slide-card','snap-cover'])
 def test_sealed(self):
  d=json.loads((R/'examples/sealed-stand.json').read_text());r=run(d);self.assertEqual(r['assembly']['status'],'FEASIBLE');self.assertIn('INFEASIBLE',r['service_roundtrip']['status'])
 def test_tool(self):
  d=copy.deepcopy(D);d['tools']=[];self.assertIn('INFEASIBLE',run(d)['service_access']['status'])
 def test_retention(self):
  d=copy.deepcopy(D);d['service']['retain'].append('cover');self.assertIn('INFEASIBLE',run(d)['service_roundtrip']['status'])
 def test_conflict(self):
  d=copy.deepcopy(D);d['operations'][0]['absent'].append('base');self.assertRaises(ValueError,run,d)
 def test_access_not_repair(self):
  d=copy.deepcopy(D);d['operations'].append({'id':'drop-base','part':'base','kind':'remove'});d['operations'][0]['tools']=['unavailable'];r=run(d);self.assertEqual(r['service_access']['status'],'FEASIBLE');self.assertIn('INFEASIBLE',r['service_roundtrip']['status'])
