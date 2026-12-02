import json, sys, unittest, subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from control import run

class TestModelBoundary(unittest.TestCase):
    def example(self,name):return json.loads((ROOT/'examples'/name).read_text())
    def test_actuator_delay_not_silently_zero(self):
        d=self.example('servo.json');d['actuator_delay']=1
        with self.assertRaisesRegex(ValueError,'unsupported'):run(d)
    def test_direct_feedthrough_not_silently_zero(self):
        d=self.example('servo.json');d['D']=1
        with self.assertRaisesRegex(ValueError,'unsupported'):run(d)
    def test_coupled_disturbance_model_not_silently_box(self):
        d=self.example('tube.json');d['tube']['shared_noise']=True
        with self.assertRaisesRegex(ValueError,'unsupported'):run(d)
    def test_asymmetric_command_constraint_not_silently_ignored(self):
        d=self.example('tube.json');d['tube']['input_bounds']=[0,1]
        with self.assertRaisesRegex(ValueError,'unsupported'):run(d)
