import sys,unittest
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from positive_moment_envelope import solve, moment, endpoints

class TestPositiveMomentEnvelope(unittest.TestCase):
    def case(self,**kwargs):
        return {'moments':['1/2','3/16','3/32'],'support':['0','1'],'powers':[3,4,5],**kwargs}
    def test_example(self):
        r=solve(self.case())
        self.assertEqual(r['bounds'][0]['lower'],'3/64')
        self.assertEqual(r['bounds'][0]['upper'],'21/320')
        self.assertTrue(r['bounds'][0]['lower_attained'])
        self.assertEqual(r['bounds'][1]['lower'],'3/128')
        self.assertEqual(r['bounds'][1]['upper'],'183/3200')
    def test_open(self):
        r=solve(self.case(boundary='open'))
        self.assertEqual(r['status'],'COMPATIBLE_OPEN')
        self.assertFalse(r['bounds'][0]['upper_attained'])
        self.assertFalse(r['bounds'][0]['lower_attained'])
        self.assertEqual(r['bounds'][0]['upper'],'21/320')
        for a in r['interior_approximants']:
            for key in ('lower_profile','upper_profile'):
                nodes=[(F(q),F(w)) for q,w in a[key]]
                self.assertTrue(all(0<q<1 and w>0 for q,w in nodes))
                self.assertEqual([moment(nodes,k) for k in range(3)],[F(1,2),F(3,16),F(3,32)])
    def test_degenerate_open(self):
        r=solve(self.case(moments=['1','1/2','1/4'],boundary='open'))
        self.assertEqual(r['bounds'][0]['lower'],'1/8')
        self.assertTrue(r['bounds'][0]['upper_attained'])
    def test_endpoint_max_variance(self):
        r=solve(self.case(moments=['1','1/2','1/2']))
        self.assertEqual(r['bounds'][0]['lower'],'1/2')
        self.assertEqual(r['bounds'][0]['upper'],'1/2')
        self.assertEqual(solve(self.case(moments=['1','1/2','1/2'],boundary='open'))['status'],'INCONSISTENT')
    def test_endpoint_dirac(self):
        self.assertEqual(solve(self.case(moments=['1','1','1'],boundary='open'))['status'],'INCONSISTENT')
        self.assertEqual(solve(self.case(moments=['1','1','1']))['bounds'][0]['upper'],'1')
    def test_invalid_moment_cone(self):
        self.assertEqual(solve(self.case(moments=['1','1/2','1/8']))['status'],'INCONSISTENT')
        self.assertEqual(solve(self.case(moments=['1','1/2','3/4']))['status'],'INCONSISTENT')
    def test_nontrivial_interval(self):
        nodes=[(F(1,5),F(2)),(F(1,2),F(3)),(F(4,5),F(4))]
        d=[moment(nodes,k) for k in range(3)]
        a,b=endpoints(*d,F(1,10),F(9,10))
        for k in range(3):self.assertEqual(moment(a,k),d[k]);self.assertEqual(moment(b,k),d[k])
        for k in range(3,11):self.assertLessEqual(moment(a,k),moment(nodes,k));self.assertLessEqual(moment(nodes,k),moment(b,k))
    def test_reject_unproved_scope(self):
        for arg in [self.case(moments=[.5,'3/16','3/32']),self.case(support=['-1','1']),self.case(powers=[2]),self.case(boundary='unknown'),self.case(extra='signed mixture'),self.case(moments=['0','0','0'])]:
            with self.assertRaises(ValueError):solve(arg)
if __name__=='__main__':unittest.main()
