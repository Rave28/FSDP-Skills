import copy, itertools, random, sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from order_replay import solve

def fixture():
    return {'jobs':[{'id':'long','arrivals':[2,3],'duration':5,'objects':['A','B']},{'id':'target','arrivals':[1],'duration':1,'objects':['B']}],
            'tie_priorities':[['long','target'],['target','long']], 'advance':{'long':2}, 'target':'target','horizon':4,'observations':{}}

class ReplayTests(unittest.TestCase):
    def test_earlier_gate_can_delay_target(self):
        r=solve(fixture());self.assertEqual(r['status'],'EXACT_FINITE_WORLD_RANGE');self.assertEqual(r['target_gain_extrema'],[-5,0]);self.assertEqual(r['compatible_worlds'],4);self.assertEqual(r['classification'],'HARM_OR_NO_GAIN_POSSIBLE')
    def test_observed_start_filters_worlds(self):
        d=fixture();d['observations']={'long':{'start':[3,3]}};r=solve(d);self.assertEqual(r['compatible_worlds'],2);self.assertEqual(r['target_gain_extrema'],[-5,0])
    def test_incompatible_observation_not_zero_gain(self):
        d=fixture();d['observations']={'target':{'finish':[100,100]}};r=solve(d);self.assertEqual(r['status'],'INCONSISTENT_DECLARED_WORLDS');self.assertNotIn('target_gain_extrema',r)
    def test_shared_objects_do_not_duplicate_service(self):
        r=solve(fixture());w=r['minimum_witness'];self.assertEqual(len(w['baseline']),2);self.assertEqual(w['baseline']['long']['objects'],['A','B']);self.assertEqual(w['baseline_completions'],1)
    def test_impossible_advance_and_duplicate_job(self):
        for k in range(2):
            d=fixture()
            if k==0:d['advance']={'long':4}
            else:d['jobs'][1]['id']='long'
            with self.assertRaises(ValueError):solve(d)
    def test_tie_permutation_must_be_complete(self):
        d=fixture();d['tie_priorities']=[['long','long']];self.assertRaises(ValueError,solve,d)
    def test_search_limit_not_certificate(self):
        d=fixture();d['max_worlds']=3;r=solve(d);self.assertEqual(r['status'],'SEARCH_LIMIT');self.assertNotIn('target_gain_extrema',r)
    def test_independent_permutation_oracle(self):
        rng=random.Random(162)
        for _ in range(60):
            ids=['a','b','c'];jobs=[{'id':j,'arrivals':sorted(set([rng.randint(1,4),rng.randint(1,4)])),'duration':rng.randint(1,4),'objects':[j]} for j in ids];priorities=[list(x) for x in itertools.permutations(ids)];d={'jobs':jobs,'tie_priorities':priorities,'advance':{'a':1},'target':'b','horizon':6,'observations':{}};gains=[]
            for arr in itertools.product(*(j['arrivals'] for j in jobs)):
                for priority in priorities:
                    rank={x:i for i,x in enumerate(priority)}
                    def complete(arrival):
                        admissible=[p for p in itertools.permutations(range(3)) if all((arrival[i],rank[ids[i]])<=(arrival[j],rank[ids[j]]) for i,j in zip(p,p[1:]))];self.assertEqual(len(admissible),1);t=0;finish={}
                        for i in admissible[0]:t=max(t,arrival[i])+jobs[i]['duration'];finish[ids[i]]=t
                        return finish['b']
                    gains.append(complete(arr)-complete((arr[0]-1,*arr[1:])))
            old=copy.deepcopy(d);r=solve(d);self.assertEqual(r['target_gain_extrema'],[min(gains),max(gains)]);self.assertEqual(d,old)
