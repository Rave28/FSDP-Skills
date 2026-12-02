import sys, unittest, random
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from launch_delay import solve
from geometry import polygon, translate, point

BOX=[[0,0],[1,0],[1,1],[0,1]]
def crossing():
    return {'body_a':BOX,'body_b':BOX,'path_a':[[0,[-3,0]],[6,[3,0]]],
            'path_b':[[0,[0,-3]],[6,[0,3]]], 'delay':[0,6]}

def at(path,t):
    if t<=path[0][0]: return point(path[0][1])
    for (a,p),(b,r) in zip(path,path[1:]):
        if t<=b:
            z=F(t-a,b-a) if type(t-a) is int else (t-a)/F(b-a)
            return tuple(x+z*(y-x) for x,y in zip(point(p),point(r)))
    return point(path[-1][1])

def direct_collision(d,delay):
    # Different elimination order: fix delay, split at time knots, check each
    # relative segment with the original static-obstacle translation solver.
    a,b=d['path_a'],d['path_b']; ts=sorted({F(0), *(F(t) for t,_ in a),*(F(t)+delay for t,_ in b)})
    def rel(t): return tuple(x-y for x,y in zip(at(a,t),at(b,t-delay)))
    P,Q=polygon(d['body_a']),polygon(d['body_b'])
    return any(translate(P,Q,rel(t),rel(u))['collision_interval'] is not None for t,u in zip(ts,ts[1:]))

def forbidden(r,d):return any(x[0]<=d<=x[1] for x in r['forbidden'])

class LaunchDelayTests(unittest.TestCase):
    def test_crossing(self):
        r=solve(crossing()); self.assertEqual(r['forbidden'],[[F(0),F(2)]])
        self.assertEqual(r['safe'],[{'interval':[F(2),F(6)],'closed':[False,True],'witness':F(4)}])
    def test_singleton_contact(self):
        d=crossing();d['delay']=[2,2];r=solve(d);self.assertEqual(r['status'],'NO_SAFE_DELAY');self.assertEqual(r['forbidden'],[[2,2]])
    def test_singleton_clear(self):
        d=crossing();d['delay']=[3,3];r=solve(d);self.assertEqual(r['safe'][0]['interval'],[3,3]);self.assertEqual(r['safe'][0]['closed'],[True,True])
    def test_initial_wait_contact(self):
        d=crossing();d['path_b']=[[0,[0,0]],[6,[0,6]]];self.assertTrue(forbidden(solve(d),F(6)))
    def test_final_contact(self):
        d=crossing();d['path_b']=[[0,[0,-3]],[6,[3,0]]];self.assertEqual(solve(d)['status'],'NO_SAFE_DELAY')
    def test_disjoint_paths(self):
        d=crossing();d['path_b']=[[0,[0,10]],[6,[0,16]]];self.assertEqual(solve(d)['forbidden'],[])
    def test_two_disjoint_forbidden_windows(self):
        d=crossing();d['path_a'].append([12,[-3,0]]);d['delay']=[0,10]
        r=solve(d);self.assertEqual(r['forbidden'],[[0,2],[4,8]])
        self.assertEqual([x['closed'] for x in r['safe']],[[False,False],[False,True]])
        self.assertEqual([x['witness'] for x in r['safe']],[3,9])
    def test_rational_time_scaling(self):
        d=crossing()
        for name in ['path_a','path_b']:
            d[name]=[[str(F(t,2)),p] for t,p in d[name]]
        d['delay']=['0','3'];r=solve(d)
        self.assertEqual(r['forbidden'],[[0,1]]);self.assertEqual(r['safe'][0]['interval'],[1,3])
    def test_repeated_time_invalid(self):
        d=crossing();d['path_a'][1][0]=0
        with self.assertRaises(ValueError):solve(d)
    def test_negative_delay_invalid(self):
        d=crossing();d['delay']=[-1,2]
        with self.assertRaises(ValueError):solve(d)
    def test_endpoint_witnesses_and_fixed_delay_oracle(self):
        rng=random.Random(604)
        for i in range(64):
            d=crossing()
            if i%2: d['body_b']=[[0,0],[2,0],[0,1]]
            for name in ['path_a','path_b']:
                d[name]=[[j*2,[rng.randint(-5,5),rng.randint(-5,5)]] for j in range(1+rng.randint(1,3))]
            r=solve(d)
            for delay in [F(k,2) for k in range(13)]+[v for interval in r['forbidden'] for v in interval]:
                self.assertEqual(forbidden(r,delay),direct_collision(d,delay),(i,delay,r))
            for phase in r['phase_projections']:
                for w in phase['endpoint_witnesses']:
                    a=at(d['path_a'],w['time']);b=at(d['path_b'],w['time']-w['delay'])
                    p=tuple(x-y for x,y in zip(a,b))
                    self.assertIsNotNone(translate(polygon(d['body_a']),polygon(d['body_b']),p,p)['collision_interval'])
            for s in r['safe']: self.assertFalse(direct_collision(d,s['witness']))
if __name__=='__main__':unittest.main()
