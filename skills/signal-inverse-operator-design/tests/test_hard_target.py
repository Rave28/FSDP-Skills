import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from hard_target import conditional_range, solve_packet, digest

class HardTargetTests(unittest.TestCase):
    def test_common_offset_cancels(self):
        r=conditional_range([[1,0],[0,1]],[-1,1],[10,'23/2'],[[1,'1/10',0],[1,0,'1/10']]);self.assertEqual(r['interval'],['13/10','17/10'])
    def test_same_marginals_different_joint(self):
        r=conditional_range([[1,0],[0,1]],[-1,1],[10,'23/2'],[['11/10',0],[0,'11/10']]);self.assertEqual(r['interval'],['-7/10','37/10'])
    def test_redundant_observation_tightens(self):
        r=conditional_range([[1],[1]],[1],[0,1],[[1,0],[0,1]]);self.assertEqual(r['interval'],['0','1'])
    def test_inconsistent_record_not_vacuous(self):
        r=conditional_range([[1],[1]],[1],[0,3],[[1,0],[0,1]]);self.assertEqual(r['status'],'INCONSISTENT_RECORD')
    def test_identifiable_target_not_whole_state(self):
        r=conditional_range([[1,1]],[1,1],[2],[[1]]);self.assertEqual(r['interval'],['1','3'])
    def test_nonidentification_requires_compatibility(self):
        r=conditional_range([[1,1],[1,1]],[1,0],[0,3],[[1,0],[0,1]]);self.assertEqual(r['status'],'INCONSISTENT_RECORD')
        r=conditional_range([[1,1]],[1,0],[0],[[1]]);self.assertEqual(r['status'],'TARGET_UNBOUNDED');self.assertIn('null_witness',r)
    def test_no_error_factors(self):
        r=conditional_range([[1],[1]],[1],[2,2],[[],[]]);self.assertEqual(r['interval'],['2','2'])
    def test_zero_target(self):
        r=conditional_range([[0]],[0],[1],[[1]]);self.assertEqual(r['interval'],['0','0'])
    def test_search_limit(self):
        r=conditional_range([[1]],[1],[1],[[1]*11]);self.assertEqual(r['status'],'SEARCH_LIMIT')
    def test_exact_endpoints_have_worlds(self):
        from fractions import Fraction as Q
        A=[[1],[1]]; L=[[1,0],[0,1]]; y=[0,1]
        r=conditional_range(A,[1],y,L)
        for key,end in zip(('lower_witness','upper_witness'),r['interval']):
            v=r[key];x=list(map(Q,v['x']));z=list(map(Q,v['z']));self.assertEqual(x[0],Q(end));self.assertTrue(all(abs(t)<=1 for t in z));self.assertEqual([x[0]+z[0],x[0]+z[1]],y)
