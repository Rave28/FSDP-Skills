import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import unittest,itertools,random
from fractions import Fraction as F
from divisible_widths import slots,select,feasible
class ChainTests(unittest.TestCase):
 def test_quotient(self):
  self.assertEqual(slots([7,8],[1,2,4]),[15,7,3])
 def test_selection(self):
  self.assertEqual(select([4,3],[1,2,4],1)['index'],1)
 def test_rational(self):
  self.assertTrue(feasible(['7/3','5/3'],['1/3','2/3','2'],[2,1,1]))
 def test_infeasible(self):
  self.assertIsNone(select([2,3],[1,2,4],4)['index'])
  self.assertFalse(feasible([2,3],[1,2,4],[0,0,1]))
 def test_reject_nonchain(self):
  with self.assertRaises(ValueError):select([3,4],[2,3,4],2)
 def test_bad(self):
  for R,W,a in [([-1],[1,2],1),([1],[0,1],1),([1],[2,2],2),([1],[1,2],3),([1],[],1)]:
   with self.assertRaises(ValueError):select(R,W,a)
 def test_empty(self):self.assertIsNone(select([],[1,2,4],1)['index'])
 def test_direct_small(self):
  def ok(R,W,c):
   items=sorted([w for w,n in zip(W,c) for _ in range(n)],reverse=True)
   def rec(R,k):
    if k==len(items):return True
    for i,r in enumerate(R):
     if r>=items[k] and rec(R[:i]+(r-items[k],)+R[i+1:],k+1):return True
    return False
   return rec(tuple(R),0)
  for R in itertools.combinations_with_replacement(range(8),2):
   W=[1,2,4]
   for c in itertools.product(range(3),repeat=3):self.assertEqual(feasible(R,W,c),ok(R,W,c))
   for j,a in enumerate(W):
    z=select(R,W,a)
    if z['index'] is None:continue
    for c in itertools.product(range(3),repeat=3):
     inc=list(c);inc[j]+=1;self.assertEqual(ok(R,W,inc),ok(tuple(map(F,z['residual'])),W,c))
if __name__=='__main__':unittest.main()
