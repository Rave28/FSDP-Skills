import sys,unittest,random,itertools,json,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import partial_order as p

def example(name):return json.loads((Path(__file__).resolve().parents[1]/'examples'/name).read_text())
class Tests(unittest.TestCase):
    def test_repair(self):
        r=p.solve(example('ordering-repair.json'));self.assertEqual(r['repairs'][0]['edges'],[['first','second']]);self.assertEqual(r['original']['status'],'VIOLATION')
    def test_impossible(self):self.assertEqual(p.solve(example('ordering-impossible.json'))['status'],'NO_REPAIR_IN_MENU')
    def test_protect(self):self.assertEqual(p.solve(example('ordering-protected.json'))['status'],'NO_REPAIR_IN_MENU')
    def test_prefix(self):
        m=example('ordering-repair.json');m['forbidden']=['1'];r=p.solve(m);self.assertEqual(r['status'],'NO_REPAIR_IN_MENU');self.assertFalse(r['original']['all_events_done'])
    def test_cycle(self):
        m=example('ordering-repair.json');m['precedence']=m['offered_edges'];
        with self.assertRaises(ValueError):p.solve(m)
    def test_limit(self):
        m=example('ordering-repair.json');m['search_limit']=1;self.assertEqual(p.solve(m)['status'],'SEARCH_LIMIT')
    def test_valid_no_extra(self):
        m=example('ordering-repair.json');m['precedence']=[['first','second']];self.assertEqual(p.solve(m)['repairs'][0]['selected'],[])
    def test_oracle_exhaustive_orders(self):
        rng=random.Random(1405)
        for _ in range(80):
            S=['0','1','2'];E=['a','b','c','d'];T={e:[rng.choice(S) for _ in S] for e in E};ed=[(a,b) for a,b in itertools.combinations(E,2) if rng.random()<.3];bad=['2'] if rng.random()<.4 else [];goal=['1'];m=dict(states=S,initial='0',events=T,precedence=ed,forbidden=bad,final_allowed=goal);ok=True
            for order in itertools.permutations(E):
                if any(order.index(a)>order.index(b) for a,b in ed):continue
                x='0';valid=x not in bad
                for e in order:x=T[e][S.index(x)];valid&=x not in bad
                ok&=valid and x in goal
            self.assertEqual(p.solve(m)['original']['status']=='ALL_LINEARIZATIONS_VALID',ok)
    def test_transitive_protection(self):
        m=example('ordering-repair.json');m['precedence']=[['first','unrelated']];m['offered_edges']=[['unrelated','second']];m['protect_incomparable']=[['first','second']];r=p.solve(m);self.assertEqual(r['status'],'NO_REPAIR_IN_MENU');self.assertEqual(r['rejected'][-1]['status'],'PROTECTED_CONCURRENCY_LOST')
if __name__=='__main__':unittest.main()
