import copy,itertools,json,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from assessment_reserve import solve


def case():
    return {'target':'average-vs-maximum','rubric_revision':'r1','history_complete':True,
            'families':['D','F1','F2','F3'],'initial_exposed':[],'initial':['A','B'],
            'states':{'A':['L1'],'B':['L2']},'horizon':2,'pair_mode':'adaptive',
            'probes':[{'id':'bad','family':'F3','exposes':[],'outcomes':{'A':['a'],'B':['b']}},
                      {'id':'oral','family':'D','exposes':[],'outcomes':{'A':['a'],'B':['b']}}],
            'lessons':[{'id':'L1','exposes':['F1'],'pairs':[['F2','F3']]},
                       {'id':'L2','exposes':['F2'],'pairs':[['F1','F3']]}]}

class ReserveTests(unittest.TestCase):
    def test_choose_safe_probe(self):
        r=solve(case());self.assertEqual(r['status'],'CONDITIONAL_POLICY');self.assertEqual(r['policy']['probe'],'oral');self.assertEqual(r['worst_probes'],1)
    def test_branch_specific_pairs(self):
        p=solve(case())['policy']['branches'];self.assertEqual(p['a']['pair'],['F2','F3']);self.assertEqual(p['b']['pair'],['F1','F3'])
    def test_common_pair_stricter(self):
        d=case();d['pair_mode']='fixed';self.assertEqual(solve(d)['status'],'NO_POLICY_WITHIN_HORIZON')
    def test_fixed_pair_witness(self):
        d=case();d['families']+=['F4'];d['lessons'][0]['pairs'].append(['F3','F4']);d['lessons'][1]['pairs'].append(['F3','F4']);d['pair_mode']='fixed';r=solve(d);self.assertEqual(r['fixed_pair'],['F3','F4']);self.assertEqual(r['worst_probes'],1)
    def test_direct_preferred(self):
        d=case();d['states']['B'].append('L1');r=solve(d);self.assertEqual(r['worst_probes'],0);self.assertEqual(r['policy']['lesson'],'L1')
    def test_no_probe_horizon(self):
        d=case();d['horizon']=0;self.assertEqual(solve(d)['status'],'NO_POLICY_WITHIN_HORIZON')
    def test_exposed_diagnostic(self):
        d=case();d['initial_exposed']=['D'];self.assertEqual(solve(d)['status'],'NO_POLICY_WITHIN_HORIZON')
    def test_exposed_reserve(self):
        d=case();d['initial_exposed']=['F3'];self.assertEqual(solve(d)['status'],'NO_POLICY_WITHIN_HORIZON')
    def test_collateral_exposure(self):
        d=case();d['probes'][1]['exposes']=['F3'];self.assertEqual(solve(d)['status'],'NO_POLICY_WITHIN_HORIZON')
    def test_lesson_exposure(self):
        d=case();d['lessons'][0]['exposes'].append('F2');self.assertEqual(solve(d)['status'],'NO_POLICY_WITHIN_HORIZON')
    def test_nondeterministic_overlap(self):
        d=case();d['probes'][1]['outcomes']['A'].append('b');self.assertEqual(solve(d)['status'],'NO_POLICY_WITHIN_HORIZON')
    def test_inapplicable_probe(self):
        d=case();del d['probes'][1]['outcomes']['B'];self.assertEqual(solve(d)['status'],'NO_POLICY_WITHIN_HORIZON')
    def test_unknown_history(self):
        d=case();d['history_complete']=False;r=solve(d);self.assertEqual(r['status'],'UNRESOLVED_EXPOSURE_HISTORY');self.assertNotIn('policy',r)
    def test_empty_initial_rejected(self):
        d=case();d['initial']=[];self.assertRaises(ValueError,solve,d)
    def test_duplicate_family_rejected(self):
        d=case();d['families'].append('F1');self.assertRaises(ValueError,solve,d)
    def test_same_family_pair_rejected(self):
        d=case();d['lessons'][0]['pairs']=[['F2','F2']];self.assertRaises(ValueError,solve,d)
    def test_unknown_lesson_rejected(self):
        d=case();d['states']['A']=['missing'];self.assertRaises(ValueError,solve,d)
    def test_unknown_exposure_rejected(self):
        d=case();d['initial_exposed']=['missing'];self.assertRaises(ValueError,solve,d)
    def test_invalid_bool_horizon(self):
        d=case();d['horizon']=True;self.assertRaises(ValueError,solve,d)
    def test_unmodeled_state(self):
        d=case();d['initial'].append('C');self.assertRaises(ValueError,solve,d)
    def test_limit_is_not_infeasibility(self):
        d=case();d['max_states']=1;self.assertEqual(solve(d)['status'],'SEARCH_LIMIT')
    def test_no_input_mutation(self):
        d=case();b=copy.deepcopy(d);solve(d);self.assertEqual(d,b)
    def test_stable_order(self):
        d=case();r=solve(d);d['probes'].reverse();d['lessons'].reverse();self.assertEqual(solve(d)['policy'],r['policy'])
    def test_two_steps(self):
        d=case();d['families']+=['Q'];d['states']['C']=['L2'];d['initial'].append('C');d['probes']=[{'id':'p','family':'D','exposes':[],'outcomes':{'A':['x'],'B':['y'],'C':['x']}},{'id':'q','family':'Q','exposes':[],'outcomes':{'A':['a'],'B':['a'],'C':['c']}}];r=solve(d);self.assertEqual(r['worst_probes'],2)
        d['horizon']=1;self.assertEqual(solve(d)['status'],'NO_POLICY_WITHIN_HORIZON')

if __name__=='__main__':unittest.main()
