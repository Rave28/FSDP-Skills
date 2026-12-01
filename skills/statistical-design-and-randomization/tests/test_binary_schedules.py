import itertools,sys,unittest,copy
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from binary_schedules import solve,digest

def design(n=4,groups=None,weights=None,alpha='1/5'):
    units=[f'u{i}' for i in range(n)]; groups=groups or [units]
    a=[list(x) for x in itertools.product((0,1),repeat=n) if sum(x)==n//2]
    weights=weights or [1]*len(a); tot=sum(weights)
    return {'scope':{'population_id':'finite-P','intervention_id':'T','comparator_id':'C','outcome_id':'binary-Y','horizon_id':'H'},'units':units,'strata':[{'id':f'g{i}','units':g} for i,g in enumerate(groups)],'assignments':[{'assignment':z,'probability':str(F(w,tot))} for z,w in zip(a,weights)],'alpha':alpha,'statistic':'MAX_STRATUM_HT_DEVIATION'}
def record(d,z,y):return {'design_sha256':digest(d),'assignment':z,'outcomes':y}
def run(d,z,y):return solve(d,record(d,z,y),digest(d))
class Schedules(unittest.TestCase):
    def test_support_matches_brute(self):
        d=design(groups=[['u0','u1'],['u2','u3']]);z=[1,0,1,0];y=[1,None,0,1]
        r=run(d,z,y); expected=set()
        for w in itertools.product(itertools.product((0,1),repeat=2),repeat=4):
            if all(v is None or w[i][z[i]]==v for i,v in enumerate(y)):
                expected.add((sum(w[i][1]-w[i][0] for i in (0,1)),sum(w[i][1]-w[i][0] for i in (2,3))))
        self.assertEqual({tuple(x['totals']) for x in r['rows']},expected)
        self.assertEqual(r['compatible_schedules'],32)
    def test_weighted_oracle_and_witness(self):
        d=design(weights=[1,2,3,4,5,6]);z=d['assignments'][0]['assignment'];y=[0,1,0,1];r=run(d,z,y)
        a=[x['assignment'] for x in d['assignments']];p=[F(x['probability']) for x in d['assignments']];pi=[sum(v*t[i] for v,t in zip(p,a)) for i in range(4)]
        def score(w,t):
            effect=sum(b-a for a,b in w)/F(4);estimate=sum(F(w[i][1],1)/pi[i] if t[i] else -F(w[i][0],1)/(1-pi[i]) for i in range(4))/4
            return abs(estimate-effect)
        expected={}
        for w in itertools.product(itertools.product((0,1),repeat=2),repeat=4):
            if any(w[i][z[i]]!=v for i,v in enumerate(y)):continue
            v=sum(b-a for a,b in w);pv=sum(pr for t,pr in zip(a,p) if score(w,t)>=score(w,z));expected[v]=max(expected.get(v,F(0)),pv)
        for row in r['rows']:
            self.assertEqual(F(row['p_max']),expected[row['totals'][0]])
            w=row['witness'];self.assertEqual(sum(b-a for a,b in w),row['totals'][0]);self.assertEqual(sum(pr for t,pr in zip(a,p) if score(w,t)>=score(w,z)),expected[row['totals'][0]])
    def test_exact_coverage_weighted_arbitrary_missing(self):
        d=design(weights=[1,2,3,4,5,6],alpha='1/4',groups=[['u0','u1'],['u2','u3']]);w=[(0,1),(1,0),(0,1),(1,1)];true=[0,1];bad=F(0)
        for j,a in enumerate(d['assignments']):
            z=a['assignment'];y=[w[i][z[i]] for i in range(4)];y[j%4]=None
            if true not in run(d,z,y)['accepted_total_vectors']:bad+=F(a['probability'])
        self.assertLessEqual(bad,F(1,4))
    def test_all_three_unit_worlds_coverage(self):
        d=design(3,weights=[1,2,3],alpha='1/3');max_failure=F(0)
        for w in itertools.product(itertools.product((0,1),repeat=2),repeat=3):
            true=[sum(b-a for a,b in w)];bad=F(0)
            for j,a in enumerate(d['assignments']):
                z=a['assignment'];y=[w[i][z[i]] for i in range(3)]
                if (sum(y)+j)%2:y[j]=None
                if true not in run(d,z,y)['accepted_total_vectors']:bad+=F(a['probability'])
            max_failure=max(max_failure,bad)
        self.assertLessEqual(max_failure,F(1,3))
    def test_missing_cannot_remove_vector(self):
        d=design();z=d['assignments'][1]['assignment'];full=run(d,z,[0,1,1,0]);partial=run(d,z,[None,1,1,0]);self.assertTrue(set(map(tuple,full['accepted_total_vectors']))<=set(map(tuple,partial['accepted_total_vectors'])))
    def test_bad_inputs(self):
        d=design();z=d['assignments'][0]['assignment'];r=record(d,z,[1,0,1,0]);
        with self.assertRaises(ValueError):solve(d,r,'0'*64)
        for edit in ['weight','duplicate','positivity','strata','stat']:
            x=copy.deepcopy(d)
            if edit=='weight':x['assignments'][0]['probability']='1/2'
            if edit=='duplicate':x['assignments'][0]['assignment']=x['assignments'][1]['assignment']
            if edit=='positivity':x['assignments']=[{'assignment':z,'probability':'1'}]
            if edit=='strata':x['strata'][0]['units']=['u0']
            if edit=='stat':x['statistic']='CHOSEN_AFTER_OUTCOMES'
            with self.assertRaises(ValueError):run(x,z,[1,0,1,0])
        with self.assertRaises(ValueError):run(d,z,[True,0,1,0])
        with self.assertRaises(ValueError):run(d,[0,0,0,0],[1,0,1,0])
    def test_limit_not_inconsistency(self):
        d=design(10);r=run(d,d['assignments'][0]['assignment'],[None]*10);self.assertEqual(r['status'],'SEARCH_LIMIT');self.assertNotIn('accepted_total_vectors',r)
    def test_all_ties(self):
        d=design(2);r=run(d,[1,0],[0,0]);self.assertIn([0],r['accepted_total_vectors'])
if __name__=='__main__':unittest.main()
