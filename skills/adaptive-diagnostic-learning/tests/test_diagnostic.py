import json, subprocess, sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from diagnostic import solve, InputError

def model(k=0):
    return {'phase':'p1','items':[{'id':x,'family':x,'alphabet':['0','1'],'exposure':'fresh','cost':'0'} for x in ('q1','q2','q3','q4')],
            'actions':['A','B'], 'hypotheses':[
                {'id':'h1','target':'adequate','budget':k,'responses':{x:['0'] for x in ('q1','q2','q3','q4')},'loss':{'A':0,'B':2}},
                {'id':'h2','target':'rival','budget':k,'responses':{x:['1'] for x in ('q1','q2','q3','q4')},'loss':{'A':2,'B':0}}], 'attempts':[]}

class DiagnosticTests(unittest.TestCase):
    def test_no_probe_if_common_action(self):
        m=model();m['hypotheses'][1]['loss']={'A':0,'B':1}
        r=solve(m,'probe');self.assertEqual(r['best']['question'],None);self.assertEqual(r['baseline']['regret'],'0')
    def test_probe_resolves(self):
        r=solve(model(),'probe');self.assertEqual(r['baseline']['regret'],'2');self.assertEqual(r['best']['question'],'q1');self.assertEqual(r['best']['total'],'0')
    def test_probe_cost(self):
        m=model();[q.update(cost='2') for q in m['items']];self.assertIsNone(solve(m,'probe')['best']['question'])
    def test_probe_slip(self):
        r=solve(model(1),'probe');self.assertIsNone(r['best']['question']);self.assertEqual(r['baseline']['regret'],'2')
    def test_used_budget(self):
        m=model(1);m['attempts']=[{'item':'q1','phase':'p1','response':'0'},{'item':'q2','phase':'p1','response':'1'}]
        r=solve(m,'probe');self.assertEqual(r['remaining'],{'h1':0,'h2':0});self.assertEqual(r['best']['question'],'q3')
    def test_inconsistent(self):
        m=model();m['attempts']=[{'item':'q1','phase':'p1','response':'0'},{'item':'q2','phase':'p1','response':'1'}]
        self.assertEqual(solve(m,'probe')['status'],'MODEL_CONFLICT')
    def test_unknown_exposure_excluded(self):
        m=model();m['items'][0]['exposure']='unknown';self.assertEqual(solve(m,'probe')['best']['question'],'q2')
    def test_taught_family_excluded(self):
        m=model();m['items'][0]['exposure']='taught';m['items'][1]['family']='q1';self.assertEqual(solve(m,'probe')['best']['question'],'q3')
    def test_transfer_one_slip(self):
        r=solve(model(1),'transfer');self.assertEqual(r['status'],'MINIMUM_FOUND');self.assertEqual(r['items'],['q1','q2','q3'])
    def test_transfer_different_budgets(self):
        m=model();m['hypotheses'][0]['budget']=2;m['hypotheses'][1]['budget']=1;self.assertEqual(len(solve(m,'transfer')['items']),4)
    def test_transfer_impossible_with_two(self):
        m=model(1);m['items'][2]['exposure']='taught';m['items'][3]['exposure']='unknown';r=solve(m,'transfer');self.assertEqual(r['status'],'INSUFFICIENT_OFFERED_ITEMS');self.assertEqual(r['witness']['responses'],{'q1':'1','q2':'0'})
    def test_transfer_overlap_sets(self):
        m=model();m['hypotheses'][0]['responses']['q1']=['0','1'];self.assertEqual(solve(m,'transfer')['items'],['q2'])
    def test_transfer_same_target(self):
        m=model();m['hypotheses'][1]['target']='adequate';self.assertEqual(solve(m,'transfer')['status'],'TARGET_ALREADY_FIXED')
    def test_budgeted_search(self):
        self.assertEqual(solve(model(1),'transfer',max_subsets=1)['status'],'SEARCH_LIMIT')
    def test_attempt_used_family(self):
        m=model(1);m['items'][1]['family']='q1';m['attempts']=[{'item':'q1','phase':'p1','response':'0'}];r=solve(m,'transfer');self.assertEqual(r['items'],['q3','q4'])
    def test_wrong_phase(self):
        m=model();m['attempts']=[{'item':'q1','phase':'p0','response':'0'}]
        with self.assertRaises(InputError):solve(m,'probe')
    def test_invalid_response(self):
        m=model();m['attempts']=[{'item':'q1','phase':'p1','response':'?'}]
        with self.assertRaises(InputError):solve(m,'probe')
    def test_duplicate_item(self):
        m=model();m['items'].append(m['items'][0])
        with self.assertRaises(InputError):solve(m,'probe')
    def test_duplicate_attempt(self):
        m=model();a={'item':'q1','phase':'p1','response':'0'};m['attempts']=[a,a]
        with self.assertRaises(InputError):solve(m,'probe')
    def test_negative_budget(self):
        m=model();m['hypotheses'][0]['budget']=-1
        with self.assertRaises(InputError):solve(m,'probe')
    def test_bool_budget(self):
        m=model();m['hypotheses'][0]['budget']=True
        with self.assertRaises(InputError):solve(m,'probe')
    def test_missing_loss(self):
        m=model();del m['hypotheses'][0]['loss']['B']
        with self.assertRaises(InputError):solve(m,'probe')
    def test_extra_key(self):
        m=model();m['unexpected']=0
        with self.assertRaises(InputError):solve(m,'probe')
    def test_empty_response_set(self):
        m=model();m['hypotheses'][0]['responses']['q1']=[]
        with self.assertRaises(InputError):solve(m,'probe')
    def test_negative_cost(self):
        m=model();m['items'][0]['cost']='-1'
        with self.assertRaises(InputError):solve(m,'probe')
    def test_fraction(self):
        m=model();m['items'][0]['cost']='1/3';m['items'][1]['cost']='2/3';m['items'][2]['cost']='1';m['items'][3]['cost']='1';self.assertEqual(solve(m,'probe')['best']['total'],'1/3')
    def test_malformed_float(self):
        m=model();m['items'][0]['cost']=0.1
        with self.assertRaises(InputError):solve(m,'probe')
    def test_taught_response_not_fresh(self):
        m=model(1);m['items'][0]['exposure']='taught';m['attempts']=[{'item':'q1','phase':'p1','response':'0'}]
        with self.assertRaises(InputError):solve(m,'probe')
    def test_no_actions(self):
        m=model();m['actions']=[]
        with self.assertRaises(InputError):solve(m,'probe')
    def test_target_diff_same_lesson(self):
        m=model();m['hypotheses'][1]['loss']={'A':0,'B':1};self.assertEqual(solve(m,'transfer')['items'],['q1'])
    def test_cli_duplicate_key(self):
        p=subprocess.run([sys.executable,str(Path(__file__).resolve().parents[1]/'scripts/diagnostic.py'),'probe','-'],input='{"phase":"a","phase":"b"}',text=True,capture_output=True)
        self.assertNotEqual(p.returncode,0);self.assertIn('duplicate',p.stderr.lower())
    def test_family_only_impossibility(self):
        m=model(1)
        for q in m['items']:q['family']='shared'
        self.assertEqual(solve(m,'transfer')['status'],'NO_ADMISSIBLE_SUITE')
    def test_invalid_phase_not_reset(self):
        m=model();m['phase']='post';m['attempts']=[{'item':'q1','phase':'pre','response':'0'}]
        with self.assertRaises(InputError):solve(m,'transfer')
    def test_multi_response_sets(self):
        m=model();m['items'][0]['alphabet']=['0','1','2'];m['hypotheses'][0]['responses']['q1']=['0','1'];m['hypotheses'][1]['responses']['q1']=['1','2']
        r=solve(m,'probe');q=r['candidates'][0];self.assertEqual(q['branches']['1']['remaining'],{'h1':0,'h2':0});self.assertEqual(q['regret'],'2')
    def test_same_family_attempt_rejected(self):
        m=model();m['items'][1]['family']='q1';m['attempts']=[{'item':'q1','phase':'p1','response':'0'},{'item':'q2','phase':'p1','response':'1'}]
        with self.assertRaises(InputError):solve(m,'probe')
    def test_zero_search_limit(self):
        self.assertEqual(solve(model(),'transfer',max_subsets=0)['status'],'SEARCH_LIMIT')
    def test_transfer_without_instructional_losses(self):
        m=model(1);m['actions']=[]
        for h in m['hypotheses']:h['loss']={}
        self.assertEqual(solve(m,'transfer')['items'],['q1','q2','q3'])
if __name__=='__main__':unittest.main()
