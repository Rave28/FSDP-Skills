import itertools, unittest, random
from fractions import Fraction as F
from common_scalar_frontier import compile_frontier, query, direct_intervals, direct_at, verify_cells, contract_digest
PIN='a'*64
EV='affine-min-id-v1'
def row(i,a,b,label=None):return (i,a,b,str(i) if label is None else label)
def comp(rows,lo=0,hi=1):return compile_frontier(rows,lo,hi,PIN,EV)
def get(f,lo=0,hi=1,pin=PIN,ev=EV):return query(f,lo,hi,pin,ev,f['contract_digest'])
class FrontierTests(unittest.TestCase):
 def test_point_only_winner(self):
  rows=[row(1,2,0),row(2,-2,2),row(0,0,1)]
  f=comp(rows);self.assertEqual(get(f)['ids'],[0,1,2]);self.assertEqual(get(f,F(1,2),F(1,2))['ids'],[0]);self.assertEqual(get(f,0,F(1,3))['ids'],[1]);self.assertTrue(verify_cells(f,rows))
 def test_common_shift(self):
  rows=[row(0,4,0,'A'),row(1,4,1,'B')];f=comp(rows)
  self.assertEqual(get(f)['ids'],[0]);self.assertEqual(get(f)['identified_property'],'A')
 def test_interior_new_winner(self):
  rows=[row(0,10,0),row(1,-10,10),row(2,0,4)];f=comp(rows)
  self.assertEqual(get(f,0,0)['ids'],[0]);self.assertEqual(get(f,1,1)['ids'],[1]);self.assertEqual(get(f,F(1,2),F(1,2))['ids'],[2])
 def test_tie_endpoint(self):
  rows=[row(2,0,0),row(0,1,0),row(1,1,0)];f=comp(rows)
  self.assertEqual(get(f,0,0)['ids'],[0]);self.assertEqual(get(f,F(1,10),1)['ids'],[2]);self.assertEqual(get(f)['ids'],[0,2])
 def test_labels(self):
  f=comp([row(0,1,0,'same'),row(1,-1,1,'same'),row(2,0,3,'other')]);r=get(f);self.assertEqual(r['ids'],[0,1]);self.assertEqual(r['identified_property'],'same')
 def test_invalid_and_stale(self):
  f=comp([row(1,1,1)]);self.assertRaises(ValueError,get,f,0,1,'b'*64);self.assertRaises(ValueError,get,f,-1,1);self.assertRaises(ValueError,get,f,1,0);self.assertRaises(ValueError,get,f,0,1,PIN,'other');self.assertRaises(ValueError,query,f,0,1,PIN,EV,'bad');self.assertRaises(ValueError,comp,[]);self.assertRaises(ValueError,comp,[row(1,1,1),row(1,0,1)]);self.assertRaises(ValueError,comp,[row(1,1,1)],1,0);self.assertRaises(ValueError,comp,[row(1,1.1,1)])
 def test_degenerate(self):
  f=comp([row(0,1,0),row(1,-1,1)],F(1,2),F(1,2));self.assertEqual(get(f,F(1,2),F(1,2))['ids'],[0]);self.assertTrue(verify_cells(f,[row(0,1,0),row(1,-1,1)]))
 def test_modified_source_and_consumer(self):
  rows=[row(0,2,0),row(1,-2,2)];f=comp(rows)
  newer=[row(0,2,10),row(1,-2,2)];self.assertNotEqual(contract_digest(rows,0,1,PIN,EV),contract_digest(newer,0,1,PIN,EV));self.assertFalse(verify_cells(f,newer));self.assertEqual(get(comp(newer))['ids'],[1])
 def test_exact_exhaustive_small(self):
  n=0
  for ab in itertools.product(list(itertools.product(range(-1,2),repeat=2)),repeat=3):
   rows=[row(i,*v) for i,v in enumerate(ab)];f=comp(rows);self.assertTrue(verify_cells(f,rows));
   for l,u in [(F(0),F(1)),(F(0),F(0)),(F(1,2),F(1,2)),(F(1,4),F(3,4))]:
    self.assertEqual(get(f,l,u)['ids'],sorted(direct_intervals(rows,l,u)))
   n+=1
  self.assertEqual(n,729)
 def test_random_rational(self):
  rng=random.Random(71211)
  for _ in range(150):
   rows=[row(i,F(rng.randint(-12,12),rng.randint(1,5)),F(rng.randint(-12,12),rng.randint(1,5))) for i in range(rng.randint(1,15))];f=comp(rows,-2,3);self.assertTrue(verify_cells(f,rows))
   for l,u in [(F(-2),F(3)),(F(-1,3),F(2,3)),(F(2,7),F(2,7))]:self.assertEqual(get(f,l,u)['ids'],sorted(direct_intervals(rows,l,u)))
 def test_checker_rejects_missing_and_wrong(self):
  import copy
  rows=[row(0,2,0),row(1,-2,2)];f=comp(rows);g=copy.deepcopy(f);g['points'].pop();self.assertFalse(verify_cells(g,rows));g=copy.deepcopy(f);g['opens'][0]=1;self.assertFalse(verify_cells(g,rows))
if __name__=='__main__':unittest.main()
