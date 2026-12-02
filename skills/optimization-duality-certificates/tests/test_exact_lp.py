import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from exact_lp import *
class Test(unittest.TestCase):
    def test_optimum(self):
        d={'bounds':[[0,10],[0,10]],'objective':[3,2],'constraints':[{'a':[1,1],'b':4},{'a':[2,1],'b':6}]};r=solve(d);self.assertEqual(r['value'],'10');self.assertEqual(r['certificate']['x'],['2','2']);self.assertEqual(solve(dict(d,mode='verify',certificate=r['certificate']))['status'],'CERTIFICATE_VALID')
    def test_infeasible(self):
        d={'bounds':[[0,1],[0,1]],'objective':[1,1],'constraints':[{'a':[-1,-1],'b':-3}]};r=solve(d);self.assertEqual(r['status'],'INFEASIBLE_CERTIFIED');self.assertEqual(solve(dict(d,mode='verify',certificate=r['certificate']))['status'],'CERTIFICATE_VALID')
    def test_min(self):self.assertEqual(solve({'bounds':[[-2,5]],'objective':[2],'sense':'min'})['value'],'-4')
    def test_lower_dimensional(self):
        r=solve({'bounds':[[1,1],[0,2]],'objective':[1,1]});self.assertEqual(r['value'],'3')
    def test_fraction(self):self.assertEqual(solve({'bounds':[[0,1]],'objective':[1],'constraints':[{'a':[3],'b':2}]})['value'],'2/3')
    def test_zero_objective(self):self.assertEqual(solve({'bounds':[[0,1]],'objective':[0]})['value'],'0')
    def test_bad_dual(self):
        d={'bounds':[[0,1]],'objective':[1]};self.assertEqual(solve(dict(d,mode='verify',certificate={'kind':'optimal','x':['1'],'multipliers':['0','0']}))['status'],'CERTIFICATE_REJECTED')
    def test_bad_primal(self):
        d={'bounds':[[0,1]],'objective':[1]};self.assertEqual(solve(dict(d,mode='verify',certificate={'kind':'optimal','x':['2'],'multipliers':['1','0']}))['status'],'CERTIFICATE_REJECTED')
    def test_false_farkas(self):self.assertEqual(solve({'mode':'verify','bounds':[[0,1]],'objective':[1],'certificate':{'kind':'infeasible','multipliers':['1','1']}})['status'],'CERTIFICATE_REJECTED')
    def test_reverse_bound(self):
        with self.assertRaises(ValueError):solve({'bounds':[[1,0]],'objective':[1]})
    def test_safe_parser(self):
        with self.assertRaises(ValueError):q('1e99999999')
    def test_duplicate(self):
        with self.assertRaises(ValueError):json.loads('{"x":1,"x":2}',object_pairs_hook=unique)
    def test_derived_large_certificate(self):
        d={'bounds':[[0,1]],'objective':['1/999999999999999989'],'constraints':[{'a':[1],'b':'1/999999999999999937'}]}
        r=solve(d);self.assertEqual(r['status'],'OPTIMAL_CERTIFIED');self.assertEqual(solve(dict(d,mode='verify',certificate=r['certificate']))['status'],'CERTIFICATE_VALID')
    def test_large_exact_dual(self):
        d={'bounds':[[0,1]],'objective':['1/999999999999999989'],'constraints':[{'a':['999999999999999937'],'b':1}]}
        r=solve(d);self.assertEqual(r['status'],'OPTIMAL_CERTIFIED');self.assertTrue(any(len(x)>25 for x in r['certificate']['multipliers']));self.assertEqual(solve(dict(d,mode='verify',certificate=r['certificate']))['status'],'CERTIFICATE_VALID')
    def test_unsupported_integrality(self):
        d={'bounds':[[0,1]],'objective':[1],'constraints':[{'a':[2],'b':1}]}
        self.assertEqual(solve(d)['value'],'1/2')
        with self.assertRaises(ValueError):solve(dict(d,integrality=[True]))
    def test_verify_unsupported_constraint(self):
        d={'bounds':[[0,1]],'objective':[1]};r=solve(d)
        self.assertEqual(solve(dict(d,mode='verify',certificate=r['certificate']))['status'],'CERTIFICATE_VALID')
        with self.assertRaises(ValueError):solve(dict(d,mode='verify',certificate=r['certificate'],extra_constraints=[{'a':[1],'b':0}]))
if __name__=='__main__':unittest.main()
