import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from aggregate_compatibility import solve

def case(kind,parts,total,qualified=True):
    return dict(kind=kind,common_record_linear=qualified,components=parts,total=total)

class AggregateCompatibility(unittest.TestCase):
    def test_historical_mean_gap(self):
        r=solve(case('mean',[[10,11],[20,21]],[40,41]));self.assertEqual(r['status'],'INCOMPATIBLE_UNDER_DECLARED_MODEL');self.assertEqual(r['allowed_total'],['30','32'])
    def test_rounding_can_rescue(self):
        self.assertEqual(solve(case('mean',[['9.5','10.5'],['19.5','20.5']],['30.5','31.5']))['overlap'],['61/2','31'])
    def test_exact_boundary(self):
        self.assertEqual(solve(case('mean',[[1,1],[2,2]],[3,3]))['status'],'NOT_EXCLUDED_BY_CHECK')
    def test_negative_mean(self):
        self.assertEqual(solve(case('mean',[[-2,-1],[3,4]],[1,3]))['allowed_total'],['1','3'])
    def test_reported_sem(self):
        r=solve(case('sem',[[123,123],[68686,68686]],[5508,5508]));self.assertEqual(r['allowed_total'],['68563','68809']);self.assertEqual(r['status'],'INCOMPATIBLE_UNDER_DECLARED_MODEL')
    def test_rounded_sem(self):
        r=solve(case('sem',[['122.5','123.5'],['68685.5','68686.5']],['5507.5','5508.5']));self.assertEqual(r['allowed_total'],['68562','68810']);self.assertIsNone(r['overlap'])
    def test_three_sem_polygon(self):
        self.assertEqual(solve(case('sem',[[3,3],[4,4],[5,5]],[0,0]))['allowed_total'],['0','12'])
    def test_one_dominates(self):
        self.assertEqual(solve(case('sem',[[7,8],[1,2],[0,1]],[4,5]))['allowed_total'],['4','11'])
    def test_unqualified_records(self):
        self.assertEqual(solve(case('sem',[[2,2],[3,3]],[20,20],False))['status'],'HOLD_UNQUALIFIED_AGGREGATION')
    def test_sem_negative(self):
        with self.assertRaises(ValueError):solve(case('sem',[[-1,1],[2,3]],[1,2]))
    def test_reversed_bounds(self):
        with self.assertRaises(ValueError):solve(case('mean',[[2,1],[2,3]],[1,2]))
    def test_wrong_types(self):
        for bad in [True,1.25,'nan','1/0']:
            with self.subTest(bad=bad),self.assertRaises(ValueError):solve(case('mean',[[bad,2],[2,3]],[1,2]))
    def test_unknown_fields(self):
        d=case('mean',[[1,2],[2,3]],[1,2]);d['pretend_verified']=True
        with self.assertRaises(ValueError):solve(d)
    def test_not_excluded_not_certified(self):
        r=solve(case('sem',[[1,1],[1,1]],[1,1]));self.assertEqual(r['status'],'NOT_EXCLUDED_BY_CHECK');self.assertIn('not',r['scope'])
