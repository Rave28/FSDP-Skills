"""Public development checks for the two preserved interfaces, not evaluation cases."""
import unittest
from fractions import Fraction
import dynamic_policy as dp
import claim_witness as cw

class Reconciliation(unittest.TestCase):
    def old_model(self):
        return {'states':{
            'a':{'actions':{'safe':'2','special_a':0},'queries':{'q':['1/3','a','a']}},
            'b':{'actions':{'safe':'2','special_b':0},'queries':{'q':['1/3','b','b']}}},
            'initial':['a','b'],'horizon':1}
    def new_model(self):
        return {'states':{'a':{'observe':{},'terminal':['safe']}},'initial':['a'],
                'operations':{},'terminals':{'safe':{'cost':2,'time':1,'load':1}},'deadline':1,'capacity':1}
    def test_rational_legacy_interface(self):
        r=dp.solve(self.old_model())
        self.assertEqual(r['cost'],Fraction(1,3)); self.assertEqual(r['policy']['query'],'q')
    def test_named_menu_claim(self):
        r=cw.check_minimum([('direct',1,True),('probe',2,True)],['direct','probe'],2,complete=True)
        self.assertEqual(r['status'],'CONTRADICTED')
    def test_modern_interface(self):
        m=self.new_model();r=dp.solve(m,order=[])
        self.assertEqual(r['cost'],2);self.assertEqual(dp.replay(m,r['policy'])['worst_cost'],2)
    def test_hybrid_schema_is_rejected(self):
        m=self.new_model(); m['horizon']=1
        with self.assertRaises(ValueError):dp.solve(m)
    def test_no_false_fixed_class_for_legacy(self):
        with self.assertRaises(ValueError):dp.solve(self.old_model(),order=[])
    def test_partial_menu_is_not_minimum(self):
        self.assertEqual(cw.check_minimum([('a','1/2',True)],['a'],'1/2',complete=False)['status'],'UPPER_BOUND_ONLY')
if __name__=='__main__':unittest.main()
