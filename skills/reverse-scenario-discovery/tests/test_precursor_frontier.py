import copy, itertools, random, sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from precursor_frontier import solve

def world(final,event=True,mid='x'):
    return {'initial':['s'],'layers':[{'s':'start'},{'m':mid},{'z':final}], 'edges':[[['s','m']],[['m','z']]],'event_states':[[],[],['z'] if event else []]}

def case():return {'deadline':1,'worlds':{'event':world('bad'),'benign':world('good',False)}}

def enumerate_paths(d):
    paths=[]
    for w,m in d['worlds'].items():
        for states in itertools.product(*(list(a) for a in m['layers'])):
            if states[0] not in m['initial'] or any([a,b] not in m['edges'][t] for t,(a,b) in enumerate(zip(states,states[1:]))):continue
            obs=tuple(m['layers'][t][s] for t,s in enumerate(states));hit=any(s in m['event_states'][t] for t,s in enumerate(states));paths.append((w,states,obs,hit))
    return paths

class TestPrecursorFrontier(unittest.TestCase):
    def test_late_separation(self):
        r=solve(case());self.assertEqual(r['earliest_separation'],2);self.assertFalse(r['separated_by_deadline']);self.assertEqual(r['frontier'][1]['collision']['event']['world'],'event')
    def test_early_separation(self):
        d=case();d['worlds']['event']['layers'][1]['m']='warning';r=solve(d);self.assertEqual(r['earliest_separation'],1);self.assertTrue(r['separated_by_deadline'])
    def test_event_window_not_terminal(self):
        d=case();d['worlds']['event']['event_states']=[[],['m'],[]];r=solve(d);self.assertEqual(r['status'],'EXACT_FRONTIER');self.assertEqual(r['frontier'][0]['collision']['event']['states'],['s','m','z'])
    def test_nonvacuous_empty_classes(self):
        d=case();d['worlds']['event']['event_states']=[[],[],[]];self.assertEqual(solve(d)['status'],'EVENT_IMPOSSIBLE');d['worlds']['benign']['edges'][0]=[];d['worlds']['event']['edges'][0]=[];self.assertEqual(solve(d)['status'],'NO_COMPLETE_HISTORY')
    def test_dead_end_is_not_complete_witness(self):
        d=case();d['worlds']['event']['edges'][1]=[];self.assertEqual(solve(d)['status'],'EVENT_IMPOSSIBLE')
    def test_persistent_world_not_stitched(self):
        d=case();d['worlds']['event']['edges'][1]=[];d['worlds']['benign']['event_states'][2]=['z'];d['worlds']['benign']['edges'][0]=[];self.assertEqual(solve(d)['status'],'NO_COMPLETE_HISTORY')
    def test_oracle_random_layered_graphs(self):
        rng=random.Random(12)
        for _ in range(40):
            worlds={}
            for w in ['p','q']:
                worlds[w]={'initial':['a','b'],'layers':[{s:rng.choice(['x','y']) for s in ['a','b']} for t in range(3)],'edges':[[[a,b] for a,b in itertools.product('ab',repeat=2) if rng.randrange(2)] for t in range(2)],'event_states':[[s for s in ['a','b'] if rng.randrange(3)==0] for t in range(3)]}
            d={'deadline':1,'worlds':worlds};p=enumerate_paths(d);e=[x for x in p if x[3]];n=[x for x in p if not x[3]];r=solve(d)
            if not e or not n:self.assertEqual(r['status'],'NO_COMPLETE_HISTORY' if not p else 'EVENT_IMPOSSIBLE' if not e else 'EVENT_INEVITABLE');continue
            for t,row in enumerate(r['frontier']):
                expected=any(a[2][:t+1]==b[2][:t+1] for a in e for b in n);self.assertEqual(bool(row['collision']),expected)
                if expected:
                    c=row['collision'];self.assertTrue(any(x[0]==c['event']['world'] and list(x[1])==c['event']['states'] for x in e));self.assertTrue(any(x[0]==c['non_event']['world'] and list(x[1])==c['non_event']['states'] for x in n))
    def test_invalid_edge(self):
        d=case();d['worlds']['event']['edges'][0]=[['s','unknown']]
        with self.assertRaises(ValueError):solve(d)
if __name__=='__main__':unittest.main()
