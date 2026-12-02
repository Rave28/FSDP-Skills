import sys,unittest,random,itertools
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from joint_circulation import solve, safe_step

# Independently check each step at every linear boundary event and between them.
def oracle_step(p,q,k):
    def diff(j,t):return F(p[0][j]-p[1][j])+t*((q[0][j]-p[0][j])-(q[1][j]-p[1][j]))
    ts={F(0),F(1)}
    for j in range(2):
        a,b=diff(j,0),diff(j,1)
        if b!=a:
            for v in (-k[0],k[1]):
                t=(v-a)/(b-a)
                if 0<=t<=1:ts.add(t)
    ts=sorted(ts);ts+= [(a+b)/2 for a,b in zip(ts,ts[1:])]
    return not any(all(-k[0]<diff(j,t)<k[1] for j in range(2)) for t in ts)

def instance(W=3,H=2):
    return {'size':[W,H],'obstacles':[],'actors':[{'id':'a','size':1,'start':[0,0],'goal':[W-1,0]}, {'id':'b','size':1,'start':[W-1,0],'goal':[0,0]}]}

class JointTests(unittest.TestCase):
    def test_impossible_corridor(self):
        r=solve(instance(H=1));self.assertEqual(r['status'],'NO_JOINT_PATH');self.assertTrue(all(v is not None for v in r['individual_distances'].values()))
    def test_passing_bay(self):
        d=instance();r=solve(d);self.assertEqual(r['status'],'MINIMUM_MAKESPAN');self.assertEqual(r['makespan'],4)
        for p,q in zip(r['schedule'],r['schedule'][1:]):self.assertTrue(oracle_step(tuple(map(tuple,p)),tuple(map(tuple,q)),[1,1]))
    def test_swap_is_collision(self):self.assertFalse(safe_step(((0,0),(1,0)),((1,0),(0,0)),(1,1)))
    def test_parallel_following_allowed(self):self.assertTrue(safe_step(((0,0),(1,0)),((1,0),(2,0)),(1,1)))
    def test_diagonal_exchange_collision(self):self.assertFalse(safe_step(((0,0),(1,0)),((1,0),(1,1)),(1,1)))
    def test_horizon(self):
        d=instance();d['horizon']=1;self.assertEqual(solve(d)['status'],'HORIZON_EXHAUSTED')
    def test_state_limit(self):
        d=instance();d['state_limit']=1;self.assertEqual(solve(d)['status'],'SEARCH_LIMIT')
    def test_invalid_goal_overlap(self):
        d=instance();d['actors'][1]['goal']=[2,0]
        with self.assertRaises(ValueError):solve(d)
    def test_large_body_not_point(self):
        d={'size':[5,2],'obstacles':[[2,1]],'actors':[{'id':'a','size':2,'start':[0,0],'goal':[3,0]},{'id':'b','size':1,'start':[4,0],'goal':[0,0]}]}
        r=solve(d);self.assertEqual(r['status'],'NO_JOINT_PATH');self.assertIsNone(r['individual_distances']['a'])
    def test_pair_motion_exhaustive(self):
        ps=list(itertools.product(range(3),repeat=2));moves=lambda a:[b for b in ps if sum(abs(x-y) for x,y in zip(a,b))<=1]
        for p in itertools.product(ps,repeat=2):
            for q in itertools.product(*(moves(a) for a in p)):
                for sizes in [(1,1),(1,2),(2,1),(2,2)]:self.assertEqual(safe_step(p,q,sizes),oracle_step(p,q,sizes))
    def test_independent_layer_oracle(self):
        rng=random.Random(605);cells=set(itertools.product(range(3),range(2)))
        for _ in range(50):
            a,b,c,d=rng.sample(sorted(cells),4);obs={p for p in cells-{a,b,c,d} if rng.random()<.5};free=cells-obs;start=(a,b);goal=(c,d)
            s={'size':[3,2],'obstacles':list(map(list,obs)),'actors':[{'id':'a','size':1,'start':list(a),'goal':list(c)},{'id':'b','size':1,'start':list(b),'goal':list(d)}]}
            reached={start};dist=None
            # Layer closure by full product enumeration, independent of solver successors.
            for n in range(len(free)**2+1):
                if goal in reached:dist=n;break
                nxt={q for q in itertools.product(free,repeat=2) if any(all(sum(abs(x-y) for x,y in zip(u,v))<=1 for u,v in zip(p,q)) and oracle_step(p,q,(1,1)) for p in reached)}
                if nxt==reached:break
                reached=nxt
            r=solve(s);self.assertEqual(r.get('makespan'),dist)
if __name__=='__main__':unittest.main()
