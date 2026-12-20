import unittest
from itertools import product
from composed_value import solve

def model(cost=1, deadline=2):
    return {'initial':['a','b'],'states':{'a':{'losses':{'direct':4,'special':0},'observe':{'test':[['a','a']]}},'b':{'losses':{'direct':4,'special':9},'observe':{'test':[['b','b']]}}},'operations':{'test':{'cost':cost,'time':1,'load':1}},'terminals':{'direct':{'time':1,'load':1},'special':{'time':1,'load':1}},'deadline':deadline,'capacity':2}

class Tests(unittest.TestCase):
    def test_value(self):
        m=model();m['states']['b']['losses']['direct']=0
        self.assertEqual(solve(m)['loss'],1)
        self.assertEqual(solve(m,[])['loss'],4)
    def test_direct_tie(self):
        self.assertEqual(solve(model())['policy'],{'terminal':'direct'})
    def test_late(self):
        self.assertEqual(solve(model(deadline=1))['loss'],4)
    def test_missing(self):
        m=model();m['states']['a']['observe']['test']=[['?','a']];m['states']['b']['observe']['test']=[['?','b']]
        self.assertEqual(solve(m)['loss'],4)
    def test_state_change(self):
        m=model();m['states']['a']['observe']['test']=[['x','c']];m['states']['b']['observe']['test']=[['x','c']];m['states']['c']={'losses':{'special':-3},'observe':{}}
        self.assertEqual(solve(m)['loss'],-2)
    def test_grid_direct_enumeration(self):
        for a,b,c,d,k in product(range(3),repeat=5):
            m=model(k);m['states']['a']['losses']={'direct':a,'special':b};m['states']['b']['losses']={'direct':c,'special':d}
            expected=min(max(a,c),max(b,d),k+max(min(a,b),min(c,d)))
            self.assertEqual(solve(m)['loss'],expected)
    def test_invalid(self):
        m=model();m['states']['a']['losses']['direct']=None
        with self.assertRaises(ValueError):solve(m)
    def test_infeasible(self):
        m=model();m['capacity']=0
        self.assertIsNone(solve(m)['loss'])

class FixedSubsequenceTests(unittest.TestCase):
    def branch_specific(self, reverse=False):
        # The allowed STOP incurs 100 foregone value, not a cash outflow.
        states = {}
        for branch in 'AB':
            for stage in range(3):
                name = branch + str(stage)
                losses = {'stop':100}
                obs = {}
                if stage == 0:
                    obs['screen'] = [[branch,name]]
                if stage == 0:
                    op = 'q1' if branch == 'A' else 'q2'
                    obs[op] = [['ok',branch+('1' if reverse else '2')]]
                if reverse and stage == 1:
                    op = 'q2' if branch == 'A' else 'q1'
                    obs[op] = [['ok',branch+'2']]
                if stage == 2:
                    losses['done'] = 0
                states[name] = {'losses':losses,'observe':obs}
        return {'initial':['A0','B0'],'states':states,
                'operations':{q:{'cost':10,'time':1,'load':1} for q in ('screen','q1','q2')},
                'terminals':{a:{'time':1,'load':1} for a in ('stop','done')},
                'deadline':4 if reverse else 3,'capacity':4 if reverse else 3}

    def test_skipping_erases_weak_comparator_advantage(self):
        from composed_value import compare
        c = compare(self.branch_specific())
        self.assertEqual([c[k]['loss'] for k in ('direct','best_fixed','best_fixed_subsequence','adaptive')],
                         [100,100,20,20])

    def test_real_order_reversal(self):
        from composed_value import compare
        c = compare(self.branch_specific(reverse=True))
        # Direct proof: common screen is necessary; A then needs q1,q2,
        # B needs q2,q1. No single order contains both subsequences.
        self.assertEqual([c[k]['loss'] for k in ('direct','best_fixed','best_fixed_subsequence','adaptive')],
                         [100,100,100,30])

    def test_deadline_prevents_reverse_order(self):
        from composed_value import compare
        m = self.branch_specific(reverse=True)
        m['deadline'] = 3
        self.assertTrue(all(v['loss']==100 for v in compare(m).values()))

    def test_expensive_evidence_prefers_direct(self):
        from composed_value import compare
        m = self.branch_specific(reverse=True)
        m['operations']['screen']['cost'] = 100
        self.assertTrue(all(v['loss']==100 for v in compare(m).values()))

    def test_skipping_requires_a_declared_order(self):
        with self.assertRaises(ValueError):
            solve(self.branch_specific(), allow_skip=True)
