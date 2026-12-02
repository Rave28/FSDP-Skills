import unittest, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from bilateral_thresholds import analyze as trade
from scenario_decisions import evaluate, extremum, reserve, Q

class Trade(unittest.TestCase):
    def test_minimum_subsidy(self):
        r=trade({'values':[4,10],'costs':[2,8],'trade':[[1,0],[1,1]]})
        self.assertEqual(r['minimum_worst_subsidy'], Q(4)); self.assertFalse(r['exact_balance']['feasible'])
    def test_nonmonotone(self):
        self.assertEqual(trade({'values':[4,10],'costs':[2,8],'trade':[[1,0],[0,1]]})['status'],'DSIC_IR_INFEASIBLE')
    def test_all_win(self):
        r=trade({'values':[4,6],'costs':[1,3],'trade':[[1,1],[1,1]],'operator_cost':1})
        self.assertEqual(r['minimum_worst_subsidy'],0); self.assertTrue(r['exact_balance']['feasible'])
        self.assertEqual(r['exact_balance']['buyer_payments'],[[4,4],[4,4]])
    def test_no_trade(self):
        r=trade({'values':[1,2],'costs':[3,4],'trade':[[0,0],[0,0]]})
        self.assertTrue(r['exact_balance']['feasible']); self.assertEqual(r['minimum_worst_subsidy'],0)
    def test_weak_not_exact(self):
        r=trade({'values':[3,5],'costs':[1,2],'trade':[[1,0],[1,1]]})
        self.assertEqual(r['minimum_worst_subsidy'],0); self.assertFalse(r['exact_balance']['feasible'])
    def test_cycle_operator_cost(self):
        r=trade({'values':[9,10],'costs':[1,2],'trade':[[1,1],[1,1]],'operator_cost':[[0,0],[0,1]]})
        self.assertFalse(r['exact_balance']['feasible']); self.assertEqual(r['minimum_worst_subsidy'],0)
    def test_cycle_certificate(self):
        r=trade({'values':[9,10],'costs':[1,2],'trade':[[1,1],[1,1]],'operator_cost':[[0,0],[0,1]]})
        w=r['exact_balance']['obstruction']
        self.assertEqual(w['kind'],'CYCLE_INCONSISTENCY')
        self.assertEqual(w['tree_path'][0],w['edge'][0]); self.assertEqual(w['tree_path'][-1],w['edge'][1])
        self.assertNotEqual(w['tree_path_sum'],w['required_offset_difference'])
    def test_interval_certificate(self):
        r=trade({'values':[3,5],'costs':[1,2],'trade':[[1,0],[1,1]]})
        w=r['exact_balance']['obstruction']['component'];self.assertTrue(w['lower_nodes'] and w['upper_nodes']);self.assertGreater(*w['root_interval'])
    def test_invalid(self):
        for x in [ {'values':[4,4],'costs':[1],'trade':[[1],[1]]}, {'values':[4],'costs':[1],'trade':[[2]]}, {'values':[4],'costs':[1],'trade':[[1]],'operator_cost':-1}, {'values':[4],'costs':[1],'trade':[[1]],'operator_cost':True} ]:
            with self.subTest(x=x), self.assertRaises(ValueError): trade(x)

class Scenarios(unittest.TestCase):
    def case(self):
        return {'scenarios':['L','H'],'reserve_limit':10,'objectives':{'gain':'max','reserve_required':'min'},'policies':[
          {'id':'A','runs':[{'scenario':'L','history':[['start']], 'actions':['offer'], 'flows':[-3,4], 'metrics':{'gain':1}}, {'scenario':'H','history':[['start']],'actions':['offer'],'flows':[-3,12],'metrics':{'gain':9}}]},
          {'id':'B','runs':[{'scenario':'L','history':[['start']], 'actions':['offer2'], 'flows':[-3,3], 'metrics':{'gain':0}}, {'scenario':'H','history':[['start']],'actions':['offer2'],'flows':[-3,11],'metrics':{'gain':8}}]}]}
    def test_reserve(self): self.assertEqual(reserve([-6,-5,20]),11)
    def test_same_world(self): self.assertEqual(evaluate(self.case())['comparisons'][0]['pointwise'],'A_DOMINATES')
    def test_hindsight(self):
        d=self.case(); d['policies'][0]['runs'][1]['actions']=['other']
        self.assertEqual(evaluate(d)['policies']['A']['status'],'INADMISSIBLE')
    def test_cash_hard(self):
        d=self.case(); d['reserve_limit']=2
        self.assertEqual(evaluate(d)['feasible_set'],[])
    def test_missing(self):
        d=self.case(); d['policies'][1]['runs'][0]['metrics']['gain']=None
        self.assertEqual(evaluate(d)['comparisons'][0]['pointwise'],'UNRESOLVED')
    def test_probability(self):
        v,p=extremum([Q(1),Q(9)],[Q('1/4'),Q('1/4')],[Q('3/4'),Q('3/4')])
        self.assertEqual((v,p),(Q(3),[Q('3/4'),Q('1/4')]))
    def test_universal_strict_switch(self):
        d=self.case(); d['objectives']={'gain':'max','other':'max'}
        for i,r in enumerate(d['policies'][0]['runs']): r['metrics']={'gain':int(i==0),'other':int(i==1)}
        for r in d['policies'][1]['runs']: r['metrics']={'gain':0,'other':0}
        d['probability_bounds']={'L':[0,1],'H':[0,1]}
        self.assertEqual(evaluate(d)['comparisons'][0]['expected'],'A_DOMINATES_FOR_EVERY_DISTRIBUTION')
    def test_infeasible_probability(self):
        d=self.case(); d['probability_bounds']={'L':['3/4',1],'H':['3/4',1]}
        with self.assertRaises(ValueError): evaluate(d)
    def test_hard_unknown(self):
        d=self.case(); d['metric_bounds']={'gain':{'min':0}}; d['policies'][1]['runs'][0]['metrics']['gain']=None
        self.assertEqual(evaluate(d)['policies']['B']['status'],'UNRESOLVED')
    def test_malformed_history(self):
        d=self.case(); d['policies'][0]['runs'][0]['history']=[['a'],['b']]; d['policies'][0]['runs'][0]['actions']=['x','y']
        with self.assertRaises(ValueError): evaluate(d)
    def test_missing_world(self):
        d=self.case(); d['policies'][0]['runs'].pop()
        with self.assertRaises(ValueError): evaluate(d)

if __name__=='__main__': unittest.main()
