"""Exact census design tests; all preparations are hypothetical benign cohorts."""
import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from demography import fit
try:
    from constrained_menu import solve
except ModuleNotFoundError:
    solve=None

class Tests(unittest.TestCase):
    def go(self,d):
        self.assertIsNotNone(solve,'constrained menu operation absent');return solve(d)
    def case(self):
        return dict(mode='census',fertility_max=0,observations=[],target=[1,0,0,0],menu=[dict(id='mixed-juvenile',initial=[1,1],channel='juvenile')])
    def test_boundary_reduces_menu(self):
        d=self.case();self.assertIsNone(fit(d)['rowspace_sufficient_menu']);r=self.go(d)
        self.assertEqual(r['status'],'EXACT_MINIMUM_MENU');self.assertEqual(r['selected'],['mixed-juvenile'])
    def test_same_menu_without_active_constraint(self):
        d=self.case();d['fertility_max']=1;r=self.go(d);self.assertEqual(r['status'],'NO_SUFFICIENT_OFFERED_MENU');self.assertNotEqual(*r['rival_targets'])
    def test_nonnegative_boundary_identifies_unobserved_rate(self):
        d=self.case();d['fertility_max']=1;d['target']=[0,0,1,0];d['observations']=[dict(initial=[1,1],channel='adult',value=0)];r=self.go(d)
        self.assertEqual(r['selected'],[]);self.assertEqual(r['target_interval'],[0,0])
    def test_empty_feasible_set_not_identification(self):
        d=self.case();d['observations']=[dict(initial=[0,1],channel='juvenile',value=1)];self.assertEqual(self.go(d)['status'],'NO_ADMISSIBLE_VITAL_RATES')
    def test_full_rank_independent_cohorts(self):
        d=self.case();d['fertility_max']=1;d['menu'].append(dict(id='adult-only',initial=[0,1],channel='juvenile'));r=self.go(d)
        self.assertEqual(set(r['selected']),{'mixed-juvenile','adult-only'});self.assertEqual(len(r['selected']),2)
    def test_unmodeled_preparation_rejected(self):
        d=self.case();d['menu'][0]['availability']='unknown'
        with self.assertRaises(ValueError):self.go(d)
