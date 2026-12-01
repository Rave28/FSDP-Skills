import sys, unittest,json,random,itertools
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from commit_guard import solve
from practical_exact import InputError
ROOT=Path(__file__).resolve().parents[1]
def ex(n):return json.loads((ROOT/'examples'/n).read_text())
class GuardTests(unittest.TestCase):
    def test_pareto_tradeoff(self):
        a=solve(ex('selective-commit.json'));self.assertEqual(a['selected_fields'],['global']);self.assertEqual([x['accepted_success_traces'] for x in a['pareto_representatives']],[1,2]);self.assertEqual(a['pareto_representatives'][1]['representative_fields'],['object','permission'])
    def test_preserve_benign_update(self):
        a=solve(ex('required-benign-commit.json'));self.assertEqual(a['selected_fields'],['object','permission']);self.assertEqual(a['blocked_success'],[]);self.assertEqual(len(a['blocked_prohibited']),2)
    def test_missing_token(self):
        a=solve(ex('missing-token.json'));self.assertEqual(a['status'],'NO_GUARD_IN_OFFERED_FIELDS');self.assertEqual(a['obstructions'][0]['changed_fields'],[])
    def test_nonatomic(self):
        d=ex('selective-commit.json');d['atomic_check_and_effect']=False;self.assertEqual(solve(d)['status'],'ATOMICITY_UNESTABLISHED')
    def test_bad_preview(self):
        d=ex('selective-commit.json');d['traces'][0]['preview']='other-object';self.assertRaises(InputError,solve,d)
    def test_required_bad(self):
        d=ex('selective-commit.json');d['traces'][2]['required_success']=True;self.assertRaises(InputError,solve,d)
    def test_missing_outcome(self):
        d=ex('selective-commit.json');d['states'][2]['outcomes']={};self.assertRaises(InputError,solve,d)
    def test_noncompletion_not_counted(self):
        a=solve(ex('selective-commit.json'));self.assertIn('benign-but-wrong',a['blocked_noncompletion']);self.assertNotIn('benign-but-wrong',a['accepted_success'])
    def test_no_guard_needed(self):
        d=ex('selective-commit.json');d['traces']=d['traces'][:2];a=solve(d);self.assertEqual(a['selected_fields'],[]);self.assertEqual(len(a['accepted_success']),2)
    def test_required_success_conflict(self):
        d=ex('required-benign-commit.json');d['fields']=['global'];d['states']=[dict(s,snapshot={'global':s['snapshot']['global']}) for s in d['states']];a=solve(d);self.assertEqual(a['status'],'NO_GUARD_IN_OFFERED_FIELDS');self.assertIn('theme',a['obstructions'][0]['required_success_conflicts'])
    def test_generated_direct_check(self):
        r=random.Random(604)
        for _ in range(100):
            f=[str(i) for i in range(r.randint(0,6))];p={'id':'p','snapshot':{k:'0' for k in f},'outcomes':{'go':'success'}};states=[p];ts=[{'id':'p','preview':'p','commit':'p','command':'go','required_success':True}]
            for j in range(8):
                o=r.choice(['success','prohibited','noncompletion']);s={'id':str(j),'snapshot':{k:str(r.randint(0,1)) for k in f},'outcomes':{'go':o}};states.append(s);ts.append({'id':str(j),'preview':'p','commit':str(j),'command':'go','required_success':o=='success' and bool(r.randint(0,1))})
            result=solve(dict(fields=f,states=states,traces=ts,atomic_check_and_effect=True));sol=[]
            for k in range(len(f)+1):
                for choice in itertools.combinations(f,k):
                    accepted=[(s,t) for s,t in zip(states,ts) if all(s['snapshot'][x]==p['snapshot'][x] for x in choice)];ids={t['id'] for _,t in accepted}
                    if all(s['outcomes']['go']=='success' for s,_ in accepted) and all(not t['required_success'] or t['id'] in ids for t in ts):sol.append((len(choice),len(ids)))
            if not sol:self.assertEqual(result['status'],'NO_GUARD_IN_OFFERED_FIELDS')
            else:
                k=min(x[0] for x in sol);self.assertEqual(result['minimum_field_count'],k);self.assertEqual(len(result['accepted_success']),max(n for x,n in sol if x==k))
if __name__=='__main__':unittest.main()
