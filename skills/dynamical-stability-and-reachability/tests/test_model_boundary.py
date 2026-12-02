import json, sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from stability import solve

class TestModelBoundary(unittest.TestCase):
    def example(self,name):return json.loads((ROOT/'examples'/name).read_text())
    def test_shared_disturbance_not_silently_independent(self):
        d=self.example('reach.json');d['shared_disturbance']=True
        with self.assertRaisesRegex(ValueError,'unsupported'):solve(d)
    def test_unmodeled_dwell_time(self):
        d=self.example('switching.json');d['dwell_times']=[2,3]
        with self.assertRaisesRegex(ValueError,'unsupported'):solve(d)
    def test_homogeneous_common_not_disturbed(self):
        d=self.example('common.json');d['disturbance_boxes']=[[[0,1],[0,1]]]
        with self.assertRaisesRegex(ValueError,'unsupported'):solve(d)
    def test_fixed_word_not_search_contract(self):
        d=self.example('switching.json');d['require_all_modes']=True
        with self.assertRaisesRegex(ValueError,'unsupported'):solve(d)
