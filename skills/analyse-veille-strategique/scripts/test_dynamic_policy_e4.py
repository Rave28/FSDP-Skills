import unittest
from dynamic_policy import solve

def model(cost=2, safe=True, horizon=2):
    states={}
    for w in ['a','b']:
        states[w]={'actions':{'fallback':9},'queries':{'prepare':[cost,'ready','p'+w],'read':[1,w,'e'+w]}}
        states['p'+w]={'actions':{'fallback':9},'queries':{'check':[2,w if safe else 'same','k'+w]}}
        states['k'+w]={'actions':{'fallback':9,w:0},'queries':{}}
        states['e'+w]={'actions':{'fallback':9},'queries':{}}
    return {'states':states,'initial':['a','b'],'horizon':horizon}

class DynamicTests(unittest.TestCase):
    def test_prepare_opens_option(self):
        r=solve(model()); self.assertEqual(r['cost'],4); self.assertEqual(r['policy']['query'],'prepare')
    def test_no_discrimination(self): self.assertEqual(solve(model(safe=False))['cost'],9)
    def test_expiry(self): self.assertEqual(solve(model(horizon=1))['cost'],9)
    def test_direct_cheaper(self): self.assertEqual(solve(model(cost=10))['policy'],{'act':'fallback'})
    def test_unavailable_common_query(self):
        m=model(); del m['states']['b']['queries']['prepare']; self.assertEqual(solve(m)['cost'],9)
    def test_no_common_action(self):
        m={'states':{'a':{'actions':{'a':0},'queries':{}},'b':{'actions':{'b':0},'queries':{}}},'initial':['a','b'],'horizon':0}; self.assertIsNone(solve(m)['cost'])
    def test_incompatible_costs(self):
        m=model(); m['states']['b']['queries']['prepare'][0]=3
        with self.assertRaises(ValueError): solve(m)
    def test_missing_successor(self):
        m=model(); m['states']['a']['queries']['prepare'][2]='missing'
        with self.assertRaises(ValueError): solve(m)
    def test_negative_cost(self):
        with self.assertRaises(ValueError): solve(model(cost=-1))
    def test_bool_horizon(self):
        with self.assertRaises(ValueError): solve(model(horizon=True))
    def test_zero_horizon(self): self.assertEqual(solve(model(horizon=0))['cost'],9)
    def test_shared_observation_is_not_world_identity(self): self.assertEqual(solve(model(safe=False))['policy'],{'act':'fallback'})
