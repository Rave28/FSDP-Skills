"""Fresh synthetic cost/benefit and missingness checks."""
import copy
import unittest
from economic_value import unit_economics, paired_value


def unit():
    return dict(evidence_class='scenario',quantity=20,capacity=20,repeat_orders=10,
                net_per_order='100',delivery_cost_per_order='50',extra_cost_per_order='5',
                fixed_cost='700',acquisition_cost_per_new_order='20',target_margin='2/5')

class EconomyTests(unittest.TestCase):
    def test_margin_not_profit_and_repeat_threshold(self):
        r=unit_economics(unit());self.assertEqual(r['contribution_per_order'],'45')
        self.assertEqual(r['delivery_margin'],'9/20');self.assertEqual(r['result_after_declared_costs'],'0')
        self.assertEqual(r['min_repeat_orders_for_nonnegative_result'],10)
        self.assertEqual(r['extra_cost_headroom_at_margin'],'5')
        self.assertEqual(r['extra_cost_headroom_at_break_even_per_order'],'0')

    def test_unobserved_repeat_not_zero(self):
        m=unit();m['repeat_orders']=None
        r=unit_economics(m);self.assertEqual(r['status'],'UNKNOWN_INPUTS');self.assertIn('repeat_orders',r['missing'])

    def test_capacity_not_demand(self):
        m=unit();m['capacity']=19
        self.assertEqual(unit_economics(m)['status'],'INFEASIBLE_DECLARED_CAPACITY')

    def test_no_acquisition_cost_and_impossible_break_even(self):
        m=unit();m['acquisition_cost_per_new_order']=0
        self.assertEqual(unit_economics(m)['min_repeat_orders_for_nonnegative_result'],0)
        m['fixed_cost']=1000
        self.assertIsNone(unit_economics(m)['min_repeat_orders_for_nonnegative_result'])

    def test_declared_observed_requires_reference(self):
        m=unit();m['evidence_class']='declared_observed'
        with self.assertRaises(ValueError):unit_economics(m)
        m['source_id']='ledger';m['revision']='v7';m['scope']='one cohort'
        self.assertEqual(unit_economics(m)['evidence_class'],'declared_observed')

    def test_zero_quantity_not_margin_evidence(self):
        m=unit();m['quantity']=0;m['repeat_orders']=0
        r=unit_economics(m);self.assertIsNone(r['delivery_margin']);self.assertEqual(r['result_after_declared_costs'],'-700')

    def test_sustainable_value_tradeoff_preserved(self):
        m={'objectives':{'cash':{'sense':'max','unit':'currency'},'time':{'sense':'min','unit':'minutes'},'independence':{'sense':'max','unit':'qualified_tasks'}},
           'worlds':[{'id':'no_future_demand','comparable':True,'baseline_quality':'PASS','candidate_quality':'PASS','baseline':{'cash':10,'time':12,'independence':1},'candidate':{'cash':7,'time':8,'independence':2}},
                     {'id':'future_demand','comparable':True,'baseline_quality':'PASS','candidate_quality':'PASS','baseline':{'cash':10,'time':12,'independence':1},'candidate':{'cash':15,'time':9,'independence':2}}]}
        r=paired_value(m);self.assertFalse(r['candidate_weakly_dominates']);self.assertEqual(r['ranges']['cash']['min_improvement'],'-3');self.assertEqual(r['ranges']['time']['min_improvement'],'3')
        m['worlds'][0]['candidate']['cash']=None
        self.assertEqual(paired_value(m)['status'],'UNRESOLVED_MISSING')

    def test_protected_quality_not_compensated(self):
        m={'objectives':{'cash':{'sense':'max','unit':'currency'}},'worlds':[{'id':'w','comparable':True,'baseline_quality':'PASS','candidate_quality':'FAIL','baseline':{'cash':10},'candidate':{'cash':100}}]}
        self.assertEqual(paired_value(m)['status'],'PROTECTED_OUTCOME_NOT_MET')

    def test_reject_float_and_bool(self):
        m=unit();m['net_per_order']=100.1
        with self.assertRaises(ValueError):unit_economics(m)
        m=unit();m['repeat_orders']=True
        with self.assertRaises(ValueError):unit_economics(m)

if __name__=='__main__':unittest.main()
