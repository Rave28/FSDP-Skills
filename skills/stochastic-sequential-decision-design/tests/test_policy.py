import unittest,sys,json,random,itertools,copy
from pathlib import Path
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from policy import solve

def example(name='contingent'):return json.loads((ROOT/'examples'/f'{name}.json').read_text())
def enumerate_all(d,s,k):
    if s in d['failure'] or not k or not d['actions'][s]:return [(F(s in d['failure']),F(d['terminal_rewards'][s]))]
    points=[]
    for row in d['actions'][s].values():
        for seq in itertools.product(*(enumerate_all(d,x['next'],k-1) for x in row)):
            points.append((sum(F(x['p'])*r for x,(r,v) in zip(row,seq)),sum(F(x['p'])*(F(x['reward'])+v) for x,(r,v) in zip(row,seq))))
    return points

def pareto(points):return sorted({p for p in points if not any(q[0]<=p[0] and q[1]>=p[1] and q!=p for q in points)})
def replay(d,out,node,s,k):
    nd=out['policy_nodes'][str(node)]
    assert (nd['state'],nd['remaining'])==(s,k)
    if nd.get('stop'):
        assert not k or s in d['failure'] or not d['actions'][s]
        return F(s in d['failure']),F(d['terminal_rewards'][s])
    row=d['actions'][s][nd['action']];assert set(nd['branches'])=={r['next'] for r in row}
    risk=value=F(0)
    for x in row:
        r,v=replay(d,out,nd['branches'][x['next']],x['next'],k-1)
        risk+=F(x['p'])*r;value+=F(x['p'])*(F(x['reward'])+v)
    return risk,value

class TestPolicy(unittest.TestCase):
    def test_contingent(self):
        o=solve(example());self.assertEqual((o['deterministic']['risk'],o['deterministic']['value']),(F(1,8),6))
    def test_mixture(self):
        o=solve(example('randomized'));self.assertEqual(o['deterministic']['value'],2);self.assertEqual((o['initial_mixture']['risk'],o['initial_mixture']['value']),(F(1,16),4));self.assertEqual([c['weight'] for c in o['initial_mixture']['components']],[F(1,2)]*2)
    def test_infeasible(self):self.assertEqual(solve(example('infeasible-risk'))['status'],'RISK_CAP_INFEASIBLE')
    def test_horizon_zero(self):
        d=example();d['horizon']=0;d['terminal_rewards']['start']=-4;self.assertEqual(solve(d)['deterministic']['value'],-4)
    def test_initial_failure(self):
        d=example();d['initial']='failure';d['terminal_rewards']['failure']=-7;d['risk_limit']=1;o=solve(d);self.assertEqual((o['deterministic']['risk'],o['deterministic']['value']),(1,-7))
    def test_negative_rewards(self):
        d=example();d['actions']['good']['advance'][0]['reward']=-10;d['actions']['good']['advance'][1]['reward']=-10;o=solve(d);self.assertEqual(o['deterministic']['value'],2)
    def test_limit(self):
        d=example();d['search_limit']=1;self.assertEqual(solve(d)['status'],'SEARCH_LIMIT')
    def test_policy_replay(self):
        for n in ['contingent','randomized','infeasible-risk']:
            d=example(n);o=solve(d)
            for x in o['frontier']:self.assertEqual(replay(d,o,x['policy_root'],d['initial'],d['horizon']),(x['risk'],x['value']))
            if o['initial_mixture']:
                cs=o['initial_mixture']['components'];self.assertEqual(sum(c['weight'] for c in cs),1)
                for k in ['risk','value']:self.assertEqual(sum(c['weight']*c[k] for c in cs),o['initial_mixture'][k])
    def test_exhaustive_random(self):
        r=random.Random(1301)
        for _ in range(60):
            s=['a','b','f'];d={'states':s,'initial':'a','horizon':2,'failure':['f'],'actions':{'f':{}},'terminal_rewards':{k:r.randrange(-3,4) for k in s},'risk_limit':str(F(r.randrange(5),4)),'allow_initial_mixture':True}
            for k in s[:2]:
                d['actions'][k]={}
                for a in ['a','b']:
                    x,y=r.sample(s,2);p=F(r.randrange(1,4),4);d['actions'][k][a]=[{'next':x,'p':str(p),'reward':r.randrange(-3,5)},{'next':y,'p':str(1-p),'reward':r.randrange(-3,5)}]
            points=enumerate_all(d,'a',2);o=solve(d);cap=F(d['risk_limit']);self.assertEqual([(x['risk'],x['value']) for x in o['frontier']],pareto(points))
            vals=[v for risk,v in points if risk<=cap]
            for risk,v in points:
                for rr,vv in points:
                    if risk<cap<rr:vals.append(v+(vv-v)*(cap-risk)/(rr-risk))
            self.assertEqual(o['initial_mixture']['value'] if o['initial_mixture'] else None,max(vals) if vals else None)
            for x in o['frontier']:self.assertEqual(replay(d,o,x['policy_root'],'a',2),(x['risk'],x['value']))
    def test_validation(self):
        for change in ('bad_prob','duplicate','failure_action','float','bool','state'):
            d=example();row=d['actions']['start']['inspect']
            if change=='bad_prob':row[0]['p']='1/3'
            if change=='duplicate':row[1]['next']=row[0]['next']
            if change=='failure_action':d['actions']['failure']=d['actions']['good']
            if change=='float':d['risk_limit']=.125
            if change=='bool':d['horizon']=True
            if change=='state':d['initial']='missing'
            with self.assertRaises(ValueError,msg=change):solve(d)
if __name__=='__main__':unittest.main()
