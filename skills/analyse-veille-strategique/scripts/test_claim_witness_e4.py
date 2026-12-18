import unittest
from claim_witness import check_minimum
class WitnessTests(unittest.TestCase):
    def setUp(self): self.rows=[('stop',6,True),('q1',8,True),('q2',7,True),('q3',1,False)]
    def test_scoped_minimum(self): self.assertEqual(check_minimum(self.rows,['q1','q2','q3'],7,complete=True)['status'],'MATCH_DECLARED_COMPLETE_MENU')
    def test_wrong_policy_class(self): self.assertEqual(check_minimum(self.rows,['q1','q2','q3'],8,complete=True)['status'],'CONTRADICTED')
    def test_no_test_allowed(self): self.assertEqual(check_minimum(self.rows,['stop','q1','q2'],6,complete=True)['best'],'6')
    def test_incomplete_menu(self): self.assertEqual(check_minimum(self.rows,['q1','q2'],7,complete=False)['status'],'UPPER_BOUND_ONLY')
    def test_unknown_class(self):
        with self.assertRaises(ValueError): check_minimum(self.rows,['unknown'],1,complete=True)
    def test_infeasible(self): self.assertEqual(check_minimum(self.rows,['q3'],0,complete=True)['status'],'NO_FEASIBLE_DECLARED_ROUTE')
    def test_duplicate(self):
        with self.assertRaises(ValueError): check_minimum(self.rows+[self.rows[0]],['stop'],6,complete=True)
