import copy, json, subprocess, sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from adaptive_transfer import adaptive, prerequisite, InputError

def model(rows, budgets=None, targets=None, families=None, exposures=None):
    n=len(rows[0]); ids=[f'q{i}' for i in range(n)]
    return {'phase':'fresh','actions':[], 'attempts':[], 'items':[
        {'id':q,'family':(families or ids)[i],'alphabet':['0','1'], 'exposure':(exposures or ['fresh']*n)[i],'cost':0} for i,q in enumerate(ids)],
        'hypotheses':[{'id':f'h{i}','target':(targets or [str(j) for j in range(len(rows))])[i],'budget':(budgets or [0]*len(rows))[i], 'responses':{q:list(r[j]) for j,q in enumerate(ids)},'loss':{}} for i,r in enumerate(rows)]}

def chain(k,e):
    return model([['1' if i>=j else '0' for j in range(1,k+1) for _ in range(2*e+1)] for i in range(k+1)],[e]*(k+1))

def prereq(b=0):
    return {'concepts':['a','b','c'],'prerequisites':[['a','c'],['b','c']], 'targets':['a','c'],'budget':b,'items':[{'id':x,'family':x,'exposure':'fresh','requires':r} for x,r in [('qa',['a']),('qb',['b']),('qc',['a','b','c'])]]}

class AdaptiveTests(unittest.TestCase):
    def test_chain_binary(self): self.assertEqual(adaptive(chain(7,0))['depth'],3)
    def test_same_target(self): self.assertEqual(adaptive(model([['0'],['1']],targets=['T','T']))['depth'],0)
    def test_single_slip(self): self.assertEqual(adaptive(chain(1,1))['depth'],3)
    def test_insufficient(self): self.assertEqual(adaptive(model([['0','0'],['1','1']],[1,1]))['status'],'NO_POLICY')
    def test_family_alias(self): self.assertEqual(adaptive(model([['0','0','0'],['1','1','1']],[1,1],families=['a','a','b']))['status'],'NO_POLICY')
    def test_exposed_alias(self): self.assertEqual(adaptive(model([['0','0'],['1','1']],families=['a','a'],exposures=['taught','fresh']))['status'],'NO_POLICY')
    def test_nondeterministic(self): self.assertEqual(adaptive(model([['01','0'],['01','1']]))['depth'],1)
    def test_prior_budget(self):
        m=chain(1,1);m['attempts']=[{'phase':'fresh','item':'q0','response':'0'},{'phase':'fresh','item':'q1','response':'1'}];self.assertEqual(adaptive(m)['depth'],1)
    def test_conflict(self):
        m=model([['0'],['0']]);m['attempts']=[{'phase':'fresh','item':'q0','response':'1'}];self.assertEqual(adaptive(m)['status'],'MODEL_CONFLICT')
    def test_limit(self): self.assertEqual(adaptive(chain(3,0),max_states=0)['status'],'SEARCH_LIMIT')
    def test_depth_limit(self): self.assertEqual(adaptive(chain(3,0),max_depth=1)['status'],'DEPTH_LIMIT')
    def test_wrong_phase(self):
        m=chain(1,0);m['attempts']=[{'phase':'before','item':'q0','response':'0'}]
        with self.assertRaises(InputError):adaptive(m)
    def test_family_reuse_not_allowed(self):
        m=model([['0','0'],['1','1']],families=['a','a']);m['attempts']=[{'phase':'fresh','item':'q0','response':'0'},{'phase':'fresh','item':'q1','response':'0'}]
        with self.assertRaises(InputError):adaptive(m)
    def test_invalid_limit(self):
        with self.assertRaises(InputError):adaptive(chain(1,0),max_states=True)

class PrerequisiteTests(unittest.TestCase):
    def test_principal_closure(self):
        r=prerequisite(prereq());self.assertEqual(r['status'],'MINIMUM_FOUND');self.assertEqual(set(r['items']),{'qa','qc'})
    def test_composite_does_not_isolate(self):
        m=prereq();m['items']=[m['items'][2]];r=prerequisite(m);self.assertEqual(r['status'],'NO_FIXED_BATTERY');self.assertGreater(len(r['hall']['slots']),len(r['hall']['families']))
    def test_slip_deficit(self): self.assertEqual(prerequisite(prereq(1))['status'],'NO_FIXED_BATTERY')
    def test_family_conflict(self):
        m=prereq();m['items'][0]['family']='same';m['items'][2]['family']='same';self.assertEqual(prerequisite(m)['status'],'NO_FIXED_BATTERY')
    def test_exposure(self):
        m=prereq();m['items'][1]['family']=m['items'][0]['family'];m['items'][1]['exposure']='unknown';self.assertEqual(prerequisite(m)['status'],'NO_FIXED_BATTERY')
    def test_cycle(self):
        m=prereq();m['prerequisites'].append(['c','a'])
        with self.assertRaises(InputError):prerequisite(m)
    def test_unknown_concept(self):
        m=prereq();m['items'][0]['requires']=['d']
        with self.assertRaises(InputError):prerequisite(m)
    def test_negative_budget(self):
        with self.assertRaises(InputError):prerequisite(prereq(-1))
    def test_bool_budget(self):
        with self.assertRaises(InputError):prerequisite(prereq(True))
    def test_hall_with_shared_families(self):
        m=prereq();m['items'][0]['family']='shared';m['items'][2]['family']='shared';m['items'].append({'id':'qa2','family':'unique','requires':['a'],'exposure':'fresh'});self.assertEqual(set(prerequisite(m)['items']),{'qa2','qc'})
    def test_nonprincipal_antichain(self):
        m=prereq();m['items'][0]['requires']=['a','b'];self.assertEqual(prerequisite(m)['status'],'NO_FIXED_BATTERY')
    def test_empty_requirements(self):
        m=prereq();m['items'][0]['requires']=[];self.assertEqual(prerequisite(m)['status'],'NO_FIXED_BATTERY')
if __name__=='__main__':unittest.main()
