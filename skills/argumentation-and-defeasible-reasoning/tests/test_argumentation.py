import sys,unittest,random,itertools
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import argumentation as a

def model(nodes,attacks,target,**kw):return dict(mode='analyse',arguments=nodes,attacks=attacks,target=target,**kw)
def exts(r,sem):return {frozenset(x) for x in r['semantics'][sem]['extensions']}

class Tests(unittest.TestCase):
    def test_chain(self):
        r=a.run(model(['a','b','c'],[['a','b'],['b','c']],'c'));self.assertEqual(exts(r,'grounded'),{frozenset(['a','c'])});self.assertEqual(r['minimum_admissible_defenses'],[['a','c']])
    def test_mutual_conflict(self):
        r=a.run(model(['a','b'],[['a','b'],['b','a']],'a'));self.assertEqual(exts(r,'preferred'),{frozenset(['a']),frozenset(['b'])});self.assertEqual(r['semantics']['preferred']['skeptical'],[]);self.assertEqual(r['semantics']['preferred']['omitting_witness'],['b'])
    def test_odd_cycle_no_vacuous_truth(self):
        r=a.run(model(['a','b','c'],[['a','b'],['b','c'],['c','a']],'a'));self.assertEqual(r['semantics']['stable']['status'],'NO_EXTENSIONS');self.assertIsNone(r['semantics']['stable']['skeptical']);self.assertEqual(exts(r,'preferred'),{frozenset()})
    def test_self_attack(self):
        r=a.run(model(['a'],[['a','a']],'a'));self.assertEqual(r['minimum_admissible_defenses'],[])
    def test_evidence_defense(self):
        r=a.run(dict(mode='repair',arguments=['claim','objection','protected'],optional=['evidence','irrelevant'],attacks=[['objection','claim'],['evidence','objection'],['irrelevant','protected']],target='claim',protected=['protected']))
        self.assertEqual(r['minimum_additions'],1);self.assertEqual([s['added'] for s in r['solutions']],[['evidence']])
    def test_two_joint_defenses(self):
        r=a.run(dict(mode='repair',arguments=['c','o1','o2'],optional=['e1','e2'],attacks=[['o1','c'],['o2','c'],['e1','o1'],['e2','o2']],target='c'))
        self.assertEqual(r['minimum_additions'],2);self.assertEqual(r['evaluated_subsets'],4)
    def test_protected_obstruction(self):
        r=a.run(dict(mode='repair',arguments=['c','o','p'],optional=['e'],attacks=[['o','c'],['e','o'],['e','p']],target='c',protected=['p']))
        self.assertEqual(r['status'],'NO_ADMITTED_ADDITIVE_DEFENSE')
    def test_already_skeptical(self):
        r=a.run(dict(mode='repair',arguments=['c'],optional=['e'],attacks=[],target='c'));self.assertEqual(r['minimum_additions'],0)
    def test_stable_repair_absence(self):
        r=a.run(dict(mode='repair',arguments=['c','x'],optional=[],attacks=[['x','x']],target='c',semantics='stable'));self.assertIsNone(r['minimum_additions'])
    def test_bad_input(self):
        for d in [model(['a','a'],[],'a'),model(['a'],[['a','b']],'a'),model(['a'],[],'b')]:
            with self.assertRaises(ValueError):a.run(d)
    def test_generated_independent_set_oracle(self):
        rng=random.Random(123)
        for _ in range(100):
            n=rng.randint(1,7);nodes=[str(i) for i in range(n)];A={(x,y) for x in nodes for y in nodes if rng.random()<.23};sets=[frozenset(s) for k in range(n+1) for s in itertools.combinations(nodes,k)]
            def cf(S):return not any(x in S and y in S for x,y in A)
            def defended(S,x):return all(any((z,y) in A for z in S) for y,b in A if b==x)
            adm=[S for S in sets if cf(S) and all(defended(S,x) for x in S)];comp={S for S in adm if all(x in S or not defended(S,x) for x in nodes)}
            pref={S for S in adm if not any(S<T for T in adm)};stable={S for S in sets if cf(S) and all(any((z,x) in A for z in S) for x in set(nodes)-S)}
            r=a.run(model(nodes,sorted([list(x) for x in A]),nodes[0]));self.assertEqual(exts(r,'complete'),comp);self.assertEqual(exts(r,'preferred'),pref);self.assertEqual(exts(r,'stable'),stable);self.assertEqual(exts(r,'grounded'),{frozenset.intersection(*comp)})
if __name__=='__main__':unittest.main()
