import sys,unittest,random,itertools,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import supervisor as s

def model(mode='nonblocking'):
    return dict(mode=mode,states=['idle','work','done','risky','bad','dead'],initial='idle',marked=['done'],forbidden=['bad'],events=['start','retry','finish','skip','fault','trap'],uncontrollable=['retry','fault'],transitions=[['idle','start','work'],['idle','skip','risky'],['idle','trap','dead'],['work','retry','work'],['work','finish','done'],['risky','fault','bad'],['risky','finish','done']])

def reach(start,edges):
    r={start}
    for _ in range(len(edges)):
        r|={t for a in r for t in edges[a]}
    return r

class Tests(unittest.TestCase):
    def test_nonblocking(self):
        r=s.run(model());self.assertEqual(r['reachable_states'],['done','idle','work']);self.assertEqual(r['enabled']['idle'],{'start':'work'});self.assertEqual(r['completion_paths']['idle'],['start','finish'])
    def test_nonblocking_not_termination(self):
        r=s.run(model('termination'));self.assertEqual(r['status'],'NO_SURE_TERMINATING_POLICY');self.assertNotIn('work',r['winning_states'])
    def test_controllable_retry(self):
        m=model('termination');m['uncontrollable']=['fault'];r=s.run(m);self.assertEqual(r['initial_worst_event_bound'],2);self.assertEqual(r['enabled_until_stop']['work'],{'finish':'done'})
    def test_uncontrollable_escape(self):
        m=model();m['uncontrollable'].append('skip');self.assertEqual(s.run(m)['status'],'NO_FEASIBLE_SUPERVISOR')
    def test_empty_marking(self):
        m=model();m['marked']=[];self.assertEqual(s.run(m)['viable_states'],[])
    def test_terminal_semantic_boundary(self):
        m=model();m['initial']='done';m['transitions'].append(['done','fault','bad']);self.assertEqual(s.run(m)['status'],'NO_FEASIBLE_SUPERVISOR');m['mode']='termination';self.assertEqual(s.run(m)['initial_worst_event_bound'],0)
    def test_observation_conflict(self):
        m=model();m['events'].append('fast');m['transitions'] += [['idle','fast','done'],['work','fast','bad']];m['observations']={a:('same' if a in ['idle','work'] else a) for a in m['states']};r=s.run(m)['observation_audit'];self.assertFalse(r['implementable_as_memoryless_observation_map']);self.assertEqual(r['conflicts'],[{'observation':'same','event':'fast','must_enable_in':['idle'],'must_disable_in':['work']}])
    def test_unavailable_event_not_observation_conflict(self):
        m=model();m['observations']={a:'same' for a in m['states']};self.assertTrue(s.run(m)['observation_audit']['implementable_as_memoryless_observation_map'])
    def test_invalid_transition(self):
        m=model();m['transitions'].append(['idle','start','done']);
        with self.assertRaises(ValueError):s.run(m)
    def test_generated_maximality(self):
        rng=random.Random(99)
        for _ in range(100):
            n=rng.randint(2,5);S=[str(i) for i in range(n)];E=['a','b'];U=['a'];F={x for x in S if rng.random()<.2};M={x for x in S if rng.random()<.3};T=[[x,e,rng.choice(S)] for x in S for e in E if rng.random()<.6]
            m=dict(mode='nonblocking',states=S,initial='0',marked=sorted(M),forbidden=sorted(F),events=E,uncontrollable=U,transitions=T)
            good=set()
            for bits in range(1<<n):
                K={x for i,x in enumerate(S) if bits>>i&1}
                if K&F or any(a in K and e in U and b not in K for a,e,b in T):continue
                edges={a:[b for x,e,b in T if x==a and b in K] for a in K}
                if all(reach(a,edges)&M for a in K):good|=K
            self.assertEqual(set(s.run(m)['viable_states']),good)
    def test_generated_termination_oracle(self):
        rng=random.Random(13)
        for _ in range(60):
            S=['0','1','2','3'];E=['u','c','d'];M={'3'};F={'2'};T=[[x,e,rng.choice(S)] for x in S for e in E if rng.random()<.65]
            m=dict(mode='termination',states=S,initial='0',marked=sorted(M),forbidden=sorted(F),events=E,uncontrollable=['u'],transitions=T)
            # Exhaust every stationary controllable-edge selection; longest path if no cycle or premature dead end.
            C=[(a,e,b) for a,e,b in T if e!='u' and a not in M|F];U=[(a,e,b) for a,e,b in T if e=='u' and a not in M|F]
            best={}
            for mask in range(1<<len(C)):
                ed={a:[] for a in S}
                for a,e,b in U+[c for j,c in enumerate(C) if mask>>j&1]:ed[a].append(b)
                def depth(a,seen):
                    if a in F or a in seen:return None
                    if a in M:return 0
                    if not ed[a]:return None
                    ds=[depth(b,seen|{a}) for b in ed[a]]
                    return None if None in ds else 1+max(ds)
                for a in S:
                    v=depth(a,set())
                    if v is not None:best[a]=min(best.get(a,v),v)
            self.assertEqual(s.run(m)['ranks'],best)
if __name__=='__main__':unittest.main()
