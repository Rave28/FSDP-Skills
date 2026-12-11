import itertools, json, unittest
from pathlib import Path
from aid_outcome_compiler import compile_outcomes

MODEL=json.loads((Path(__file__).resolve().parents[1] / 'references' / 'outcome-compiler-example.json').read_text())

def direct(model, selected, retained):
    costs=model['costs']; ops=tuple(costs); menus=list(map(set,model['panels']))
    witnesses=[]
    for bits in itertools.product((0,1), repeat=len(ops)):
        s={x for x,b in zip(ops,bits) if b}
        if not any(s<=m for m in menus): continue
        if not all(any(set(r)<=s for r in model['routes'][g]) for g in selected): continue
        witnesses.append(sum(costs[x] for x in s-retained))
    return min(witnesses,default=None)

class Outcomes(unittest.TestCase):
    def test_joint_beats_individually_cheapest_even_after_dedup(self):
        r=compile_outcomes(MODEL,list(MODEL['routes']),13)
        self.assertEqual(r['minimum_full_cost'],13)
        self.assertEqual(r['best_union_of_individual_minima'],16)
        self.assertEqual(r['separate_cost'],20)
        self.assertTrue(r['full_within_budget'])
    def test_budget_returns_all_inclusion_maximal_portfolios(self):
        r=compile_outcomes(MODEL,list(MODEL['routes']),11)
        self.assertFalse(r['full_within_budget'])
        self.assertEqual({tuple(x['goals']) for x in r['maximal_within_budget']},{('experiment','technical'),('cost','experiment'),('cost','technical')})
    def test_shared_source_not_offered(self):
        m={**MODEL,'panels':[[x for x in MODEL['costs'] if x!='joint_source']]}
        self.assertEqual(compile_outcomes(m,list(m['routes']),20)['minimum_full_cost'],16)
    def test_reuse_changes_remaining_cost_not_goal_contract(self):
        self.assertEqual(compile_outcomes(MODEL,list(MODEL['routes']),11,['dossier'])['minimum_full_cost'],11)
    def test_pairwise_feasibility_does_not_prove_joint(self):
        m={'costs':{'a':1,'b':1,'c':1},'routes':{'A':[['a']],'B':[['b']],'C':[['c']]},'panels':[['a','b'],['a','c'],['b','c']]}
        r=compile_outcomes(m,['A','B','C'],3)
        self.assertIsNone(r['minimum_full_cost'])
        self.assertEqual(len(r['maximal_within_budget']),3)
    def test_validation(self):
        for m in [{**MODEL,'costs':{**MODEL['costs'],'dossier':-1}},{**MODEL,'routes':{'x':[['unknown']]}},{**MODEL,'panels':[['unknown']]}]:
            with self.assertRaises(ValueError): compile_outcomes(m,[],5)
    def test_direct_oracle_all_subsets_availability_and_retention(self):
        targets=list(MODEL['routes']); count=0
        menus=[MODEL['panels'],[[x for x in MODEL['costs'] if x!='joint_source']],[[x for x in MODEL['costs'] if x not in ('tech_source','test_source')]]]
        for panels in menus:
            m={**MODEL,'panels':panels}
            for keep in [set(),{'dossier'},{'dossier','price_source'}]:
                for n in range(len(targets)+1):
                    for selected in itertools.combinations(targets,n):
                        expected=direct(m,selected,keep)
                        for budget in [0,5,9,13,20]:
                            r=compile_outcomes(m,selected,budget,keep)
                            self.assertEqual(r['minimum_full_cost'],expected)
                            self.assertEqual(r['full_within_budget'],expected is not None and expected<=budget)
                            count+=1
        self.assertEqual(count,360)

if __name__=='__main__':unittest.main()
