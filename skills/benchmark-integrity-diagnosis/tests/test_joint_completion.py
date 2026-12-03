import copy, json, sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from joint_completion import analyze
EX=json.loads((Path(__file__).resolve().parents[1]/'examples/joint-completions.json').read_text())
class JointCompletion(unittest.TestCase):
    def test_shared_completion_tightens_cartesian(self):
        r=analyze(EX);self.assertEqual(r['joint_bounds'],['0','1']);self.assertEqual(r['cartesian_bounds'],['-1','1']);self.assertEqual(r['extrema_worlds'],['w1','w3'])
    def test_exact_joint_equality(self):
        x=copy.deepcopy(EX);x['worlds']=x['worlds'][:2];r=analyze(x);self.assertEqual(r['joint_bounds'],['0','0']);self.assertEqual(r['ranking'],'TIE_IN_ALL_WORLDS')
    def test_filter_observed(self):
        x=copy.deepcopy(EX);x['tasks'][0]['observed']['B']='-1';x['offered_reads']=[['t2','B']];r=analyze(x);self.assertEqual(r['compatible_worlds'],['w2']);self.assertEqual(r['joint_bounds'],['0','0'])
    def test_inconsistent(self):
        x=copy.deepcopy(EX);x['tasks'][0]['observed']['A']='2';self.assertEqual(analyze(x)['status'],'INCONSISTENT_OBSERVATIONS')
    def test_read_reduces_uncertainty(self):
        x=copy.deepcopy(EX);x['worlds']=[x['worlds'][0],x['worlds'][2]];r=analyze(x);self.assertEqual(r['recommended_read'],['t2','B']);self.assertEqual(r['reads'][1]['worst_width'],'0')
    def test_no_float_or_observed_read(self):
        x=copy.deepcopy(EX);x['tasks'][0]['weight']=1.0;self.assertRaises(ValueError,analyze,x);x=copy.deepcopy(EX);x['offered_reads']=[['t1','A']];self.assertRaises(ValueError,analyze,x)
