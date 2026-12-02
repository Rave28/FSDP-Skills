import unittest, sys, json, random, itertools
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from industrial_ports import solve
P=Path(__file__).resolve().parents[1]
def example():return json.loads((P/'examples/coupled-production.json').read_text())
def independent(d):
    # Enumerate full open-loop schedules and use independent cumulative flow accounting.
    choices=[list(itertools.product(range(p['stage_max'][0]+1),range(p['stage_max'][1]+1))) for p in d['periods']]; best=None
    for seq in itertools.product(*choices):
        R,I,H,B=d['initial'];sum_arr=sum_u=sum_v=sum_d=sum_s=0;obj=F(0);ok=True
        for p,(u,v) in zip(d['periods'],seq):
            sum_arr+=p['arrival'];sum_d+=p['demand']; opening_R=R+sum_arr-sum_u;opening_I=I+sum_u-sum_v; opening_H=H+sum_v-sum_s
            if opening_R>d['stock_caps'][0] or u>opening_R or v>opening_I:ok=False;break
            used=[u*x+v*y for x,y in zip(*d['stage_resources'])]
            if any(x>y for x,y in zip(used,p['capacity'])):ok=False;break
            sum_u+=u;sum_v+=v;sum_s+=min(B+sum_d-sum_s,opening_H+v);closing=(R+sum_arr-sum_u,I+sum_u-sum_v,H+sum_v-sum_s,B+sum_d-sum_s)
            if any(x<0 or x>c for x,c in zip(closing,d['stock_caps']+[d['backlog_cap']])):ok=False;break
            obj+=sum(F(c)*u for c,u in zip(d['resource_costs'],used))+sum(F(c)*x for c,x in zip(d['holding_costs'],closing[:3]))+F(d['backlog_cost'])*closing[3]
        if ok and all(x>=y for x,y in zip(closing[:3],d['terminal_min'])) and closing[3]<=d['terminal_backlog_max']:best=obj if best is None else min(best,obj)
    return best
class PortsTests(unittest.TestCase):
    def test_optimum(self):
        r=solve(example());self.assertEqual(r['actions'],((2,1),(1,1),(0,2)));self.assertEqual(r['objective'],11);self.assertEqual(r['served'],4);self.assertEqual(r['terminal'],(0,0,0,0))
    def test_greedy_failure(self):
        d=example();d['mode']='replay';d['actions']=[[3,0],[0,1],[0,2]];self.assertEqual(solve(d)['status'],'TERMINAL_CONSTRAINT_FAILED')
    def test_joint_capacity(self):
        d=example();d['mode']='replay';d['actions']=[[3,1],[0,0],[0,0]];self.assertEqual(solve(d)['first_failed_period'],0)
    def test_delay(self):
        d=example();d['initial']=[3,0,0,0];d['mode']='replay';d['actions']=[[1,1],[1,1],[1,1]];self.assertEqual(solve(d)['status'],'INFEASIBLE_REPLAY')
    def test_arrival_cap(self):
        d=example();d['periods'][0]['arrival']=2;self.assertEqual(solve(d)['status'],'INFEASIBLE_IN_DECLARED_MODEL')
    def test_terminal_stock(self):
        d=example();d['terminal_min']=[1,0,0];self.assertEqual(solve(d)['status'],'INFEASIBLE_IN_DECLARED_MODEL')
    def test_initial_backlog(self):
        d=example();d['initial']=[3,1,0,1];d['periods'][0]['demand']=0;self.assertEqual(solve(d)['served'],4)
    def test_replay(self):
        d=example();r=solve(d);d['mode']='replay';d['actions']=[list(a) for a in r['actions']];rr=solve(d);self.assertEqual(rr['ledger'],r['ledger']);self.assertEqual(rr['objective'],11)
    def test_invalid(self):
        for key,value in [('initial',[3,1,0,True]),('stage_resources',[[1],[1]]),('terminal_backlog_max',5),('resource_costs',[-1,1]),('periods',[])]:
            d=example();d[key]=value
            with self.assertRaises(ValueError):solve(d)
    def test_generated_full_enum(self):
        rng=random.Random(123)
        for _ in range(80):
            d=example();d['initial']=[rng.randrange(4),rng.randrange(3),rng.randrange(2),0];d['periods']=[dict(arrival=rng.randrange(2),demand=rng.randrange(3),capacity=[rng.randrange(5),rng.randrange(6)],stage_max=[2,2]) for i in range(rng.randint(1,3))];d['terminal_backlog_max']=rng.randrange(3);d['terminal_min']=[0,rng.randrange(2),0];d['holding_costs']=[rng.randrange(2) for i in range(3)];r=solve(d);self.assertEqual(r.get('objective'),independent(d))
if __name__=='__main__':unittest.main()
