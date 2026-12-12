"""Local exact-model tests, not a native assistant behavior trial."""
import itertools
import random
import unittest

from check_preservation_frontier import plan


def fixture(resources, scenarios, budget=None, initial=()):
    return {"schema_version": 1, "resources": resources,
            "initial": list(initial), "scenarios": scenarios,
            "late_budget": budget}


def resource(id_, early, late=None, retainable=True):
    return {"id": id_, "early_cost": early,
            "late_cost": early if late is None else late,
            "retainable": retainable}


def scenario(id_, surviving, available, bundles):
    return {"id": id_, "surviving": list(surviving),
            "available": list(available), "bundles": [list(b) for b in bundles]}


def brute(case):
    """Independent direct set enumeration; share the declared menu and costs."""
    rs = {r['id']: r for r in case['resources']}
    init = set(case['initial'])
    optional = sorted(k for k, r in rs.items() if r['retainable'] and k not in init)
    best = None
    for size in range(len(optional)+1):
        for subset in itertools.combinations(optional, size):
            p = set(subset)
            early = sum(rs[k]['early_cost'] for k in p)
            costs = []
            for s in case['scenarios']:
                held = (p | init) & set(s['surviving'])
                eligible = [sum(rs[k]['late_cost'] for k in set(b)-held)
                            for b in s['bundles'] if set(b)-held <= set(s['available'])]
                if not eligible:
                    break
                costs.append(min(eligible))
            if len(costs) != len(case['scenarios']):
                continue
            worst = max(costs)
            budget = case['late_budget']
            if budget is not None and worst > budget:
                continue
            key = ((early, worst, len(p), tuple(sorted(p))) if budget is not None
                   else (early+worst, early, len(p), tuple(sorted(p))))
            if best is None or key < best[0]:
                best = key, early, worst, tuple(sorted(p))
    return None if best is None else (best[1], best[2], best[3])


class PreservationFrontierTests(unittest.TestCase):
    def check_direct(self, case):
        result = plan(case)
        exact = brute(case)
        if exact is None:
            self.assertEqual(result['status'], 'NO_PLAN')
        else:
            self.assertEqual(result['status'], 'PLAN')
            self.assertEqual((result['early_cost'], result['worst_late_cost'],
                              tuple(result['capture'])), exact)
            self.assertEqual(len(result['recourse']), len(case['scenarios']))
            for row, s in zip(result['recourse'], case['scenarios']):
                held = (set(result['capture']) | set(case['initial'])) & set(s['surviving'])
                self.assertIn(row['bundle'], [sorted(b) for b in s['bundles']])
                self.assertEqual(set(row['acquire']), set(row['bundle'])-held)
                self.assertLessEqual(set(row['acquire']), set(s['available']))
        return result

    def test_shared_alternative_beats_separate_cheapest(self):
        rs = [resource('a',3),resource('b',3),resource('c',5)]
        case = fixture(rs,[scenario('q1','abc',[],[['a'],['c']]),
                           scenario('q2','abc',[],[['b'],['c']])],0)
        self.assertEqual(self.check_direct(case)['capture'], ['c'])

    def test_defer_when_later_direct_is_equal(self):
        case=fixture([resource('x',5)], [scenario('q','x','x',[['x']])])
        self.assertEqual(self.check_direct(case)['capture'],[])

    def test_declared_joint_scenarios_not_cartesian_product(self):
        case=fixture([resource('a',2),resource('b',2)],
                     [scenario('q1','ab','a',[['a']]),scenario('q2','ab','b',[['b']])])
        self.assertEqual(self.check_direct(case)['capture'],[])

    def test_correlated_loss_of_local_and_remote(self):
        case=fixture([resource('x',1)], [scenario('both',[],[],[['x']])])
        self.assertEqual(self.check_direct(case)['status'],'NO_PLAN')

    def test_live_only_not_replaced_by_capture(self):
        case=fixture([resource('live',1,retainable=False),resource('copy',1)],
                     [scenario('q',['copy'],[],[['live','copy']])])
        self.assertEqual(self.check_direct(case)['status'],'NO_PLAN')

    def test_lost_capture_can_be_reacquired_and_charged(self):
        case=fixture([resource('x',2,3)],
                     [scenario('first','x',[],[['x']]),scenario('second',[],'x',[['x']])])
        r=self.check_direct(case)
        self.assertEqual((r['early_cost'],r['worst_late_cost'],r['worst_total_cost']),(2,3,5))

    def test_complete_bundle_no_mix_and_initial(self):
        rs=[resource('a',1),resource('b',1),resource('c',4),resource('d',4)]
        case=fixture(rs,[scenario('q','abcd',[],[['a','c'],['b','d']])],0,initial=['a'])
        self.assertEqual(self.check_direct(case)['capture'],['c'])

    def test_no_plan_is_not_vacuous_permission(self):
        self.assertEqual(self.check_direct(fixture([resource('x',1)],
            [scenario('q','x','x',[])],0))['status'],'NO_PLAN')

    def test_invalid_inputs(self):
        base=fixture([resource('x',1)], [scenario('q','x','x',[['x']])])
        import copy
        edits=[lambda c:c.update(scenarios=[]),lambda c:c.update(late_budget=True),
               lambda c:c['resources'][0].update(early_cost=-1),
               lambda c:c['resources'][0].update(retainable=1),
               lambda c:c['scenarios'][0].update(bundles=[['missing']]),
               lambda c:c['scenarios'][0].update(bundles=[[]]),
               lambda c:c['scenarios'][0].update(available=['x','x']),
               lambda c:c.update(initial=['missing']),
               lambda c:c['resources'][0].update(retainable=False) or c.update(initial=['x']),
               lambda c:c['resources'].append(resource('x',2))]
        for edit in edits:
            x=copy.deepcopy(base);edit(x)
            with self.assertRaises(ValueError): plan(x)

    def test_seeded_direct_equivalence(self):
        rng=random.Random(918072)
        for i in range(160):
            ids=[str(j) for j in range(rng.randrange(1,7))]
            rs=[resource(k,rng.randrange(0,8),rng.randrange(0,8),rng.choice([True,True,False])) for k in ids]
            eligible=[r['id'] for r in rs if r['retainable']]
            init=[k for k in eligible if rng.random()<.2]
            ss=[]
            for j in range(rng.randrange(1,5)):
                surv=[k for k in eligible if rng.random()<.8]
                avail=[k for k in ids if rng.random()<.65]
                bs=[rng.sample(ids,rng.randrange(1,len(ids)+1)) for _ in range(rng.randrange(0,5))]
                # normalize duplicate complete bundles before declaring a menu
                bs=[list(b) for b in sorted({tuple(sorted(b)) for b in bs})]
                ss.append(scenario(str(j),surv,avail,bs))
            self.check_direct(fixture(rs,ss,rng.choice([None,0,4,9]),init))

if __name__ == '__main__': unittest.main()
