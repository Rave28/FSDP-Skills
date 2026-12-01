import unittest, sys, copy
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from policy_moments import analyze

def model():
    return {'initial':[1], 'features':['one','x','y','xy'], 'terminal':[[1,0,0,0],[1,0,1,0],[1,1,0,0],[1,1,1,1]],
      'stages':[[{'route-L':[1,0,0],'route-R':[0,1,0]}],
      [{'left':[0,0,1,0],'right':[0,1,0,0],'coupled':['1/2',0,0,'1/2']},
       {'balanced':[0,'1/2','1/2',0],'coupled':['1/2',0,0,'1/2']},
       {'unreachable':[1,0,0,0]}]],
      'queries':{'sum':[0,1,1,0],'x':[0,1,0,0],'xy':[0,0,0,1]}}

class Tests(unittest.TestCase):
    def test_kernel(self):
        r=analyze(model());self.assertEqual(r['invariant_rank'],2);self.assertEqual(r['reachable'],[[0],[0,1],[0,1,2,3]]);self.assertEqual(r['queries']['sum']['range'],['1','1'])
    def test_rival(self):
        r=analyze(model());self.assertEqual(r['queries']['xy']['range'],['0','1/2']);self.assertEqual(r['queries']['x']['range'],['0','1']);self.assertTrue(r['queries']['xy']['witness']['difference']!='0')
    def test_feedback_vs_open_loop(self):
        d={'initial':['1/2','1/2'],'features':['reward'],'terminal':[[0],[1]],'stages':[[{'a':[0,1],'b':[1,0]},{'a':[1,0],'b':[0,1]}]],'queries':{'r':[1]}}
        self.assertEqual(analyze(d)['queries']['r']['range'],['0','1'])
    def test_no_control(self):
        d=model();d['stages']=[[{'a':[1,0,0]}],[{'a':[0,1,0,0]},{'a':[0,0,1,0]},{'a':[1,0,0,0]}]];self.assertEqual(analyze(d)['invariant_rank'],4)
    def test_zero_horizon(self):
        d={'initial':['1/2','1/2'],'features':['x'],'terminal':[[0],[2]],'stages':[],'queries':{'x':[1]}};self.assertEqual(analyze(d)['queries']['x']['range'],['1','1'])
    def test_unreachable_menu_cannot_add_constraints(self):
        d={'initial':[1,0],'features':['v'],'terminal':[[0],[1]],'stages':[[{'a':['1/2','1/2']},{'a':[0,1],'b':[1,0]}]],'queries':{'v':[1]}}
        self.assertEqual(analyze(d)['invariant_rank'],1)
    def test_alternative_prefix_reaches_hidden_difference(self):
        d={'initial':[1],'features':['v'],'terminal':[[0],[1]],'stages':[[{'a':[1,0],'b':[0,1]}],[{'a':[1,0]},{'a':[1,0],'b':[0,1]}]],'queries':{'v':[1]}}
        r=analyze(d);self.assertEqual(r['invariant_rank'],0);self.assertEqual(r['queries']['v']['range'],['0','1'])
    def test_dependent_features_are_not_distinct_claims(self):
        d={'initial':[1],'features':['v','duplicate'],'terminal':[[0,0],[1,1]],'stages':[[{'a':[1,0],'b':[0,1]}]],'queries':{'zero':[1,-1]}}
        r=analyze(d);self.assertEqual(r['invariant_rank'],1);self.assertEqual(r['queries']['zero']['range'],['0','0'])
    def test_malformed(self):
        for change in ['negative','sum','width','float','unknown','missing','duplicate']:
            d=model()
            if change=='negative':d['stages'][0][0]['route-L']=[-1,2,0]
            if change=='sum':d['initial']=[0]
            if change=='width':d['stages'][0][0]['route-L']=[1,0]
            if change=='float':d['initial']=[1.0]
            if change=='unknown':d['x']=0
            if change=='missing':d['stages'][1][0]={}
            if change=='duplicate':d['features']=['one','x','x','xy']
            with self.subTest(change=change), self.assertRaises(ValueError):analyze(d)
