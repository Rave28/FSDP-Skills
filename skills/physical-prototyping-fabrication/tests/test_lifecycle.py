import sys,unittest,json,copy,random
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).parents[1]/'scripts'))
from lifecycle import *
EX=Path(__file__).parents[1]/'examples'
class LifecycleTests(unittest.TestCase):
 def case(self):return json.loads((EX/'ribbon-stand-lifecycle.json').read_text())
 def test_new_material(self):
  r=solve(self.case())['designs'];self.assertEqual([r[k]['terminal']['new_input'] for k in ('modular','sealed','inspected-takeback')],[145,625,265]);self.assertEqual(r['inspected-takeback']['terminal']['reuse_throughput'],360);self.assertEqual(r['inspected-takeback']['terminal']['reuse_stock'],120)
 def test_conservation_all_steps(self):
  for d in solve(self.case())['designs'].values():
   for row in d['ledger']:self.assertEqual(row['new_input'],sum(row[k] for k in ('in_use','reuse_stock','recycling_output','disposal')))
 def test_failed_part_cannot_reuse(self):
  a=self.case();r=a['designs'][0]['rules']['card']['recovery']['card'];r['reuse']=True;r['recycle_fraction']=0
  with self.assertRaises(ValueError):solve(a)
 def test_reuse_and_recycle_disjoint(self):
  a=self.case();a['designs'][2]['rules']['card']['recovery']['base']['recycle_fraction']='1/2'
  with self.assertRaises(ValueError):solve(a)
 def test_first_event_no_recovered_stock_credit(self):
  r=solve(self.case())['designs']['inspected-takeback']['ledger'];self.assertEqual(r[1]['from_reuse_stock'],[]);self.assertEqual(r[2]['from_reuse_stock'],['base','cover'])
 def test_no_events(self):
  a=self.case();a['failures']=[];r=solve(a)['designs'];self.assertTrue(all(d['terminal']['new_input']==125 and d['terminal']['disposal']==0 for d in r.values()))
 def test_per_type_flow_oracle(self):
  rng=random.Random(128)
  for _ in range(60):
   a=self.case();a['failures']=rng.choices(['card','cover','base'],k=rng.randrange(12));r=solve(a)['designs'];m={p['id']:p['mass'] for p in a['parts']}
   for design in a['designs']:
    new=rec=waste=used=F(0);stocks={}
    for p,mp in m.items():
     stock=0;fresh=1;rp=wp=up=F(0)
     for fail in a['failures']:
      rule=design['rules'][fail]
      if p not in rule['replace']:continue
      if stock:stock-=1;up+=1
      else:fresh+=1
      x=rule['recovery'][p]
      if x['reuse']:stock+=1
      else:rp+=F(x['recycle_fraction']);wp+=1-F(x['recycle_fraction'])
     new+=mp*fresh;rec+=mp*rp;waste+=mp*wp;used+=mp*up;stocks[p]=stock
    got=r[design['id']]['terminal'];self.assertEqual((got['new_input'],got['recycling_output'],got['disposal'],got['reuse_throughput'],got['reuse_stock']),(new,rec,waste,used,sum(m[p]*stocks[p] for p in m)))
 def test_rule_must_restore_failure(self):
  a=self.case();a['designs'][0]['rules']['card']['replace']=[]
  with self.assertRaises(ValueError):solve(a)
if __name__=='__main__':unittest.main()
