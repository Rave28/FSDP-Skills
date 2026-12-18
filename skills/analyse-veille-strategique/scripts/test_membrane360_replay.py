"""Replay recovered public development fixtures, not field records."""
import unittest, json
from pathlib import Path
from membrane360 import assess, choose_panel

class TestMembraneReplay(unittest.TestCase):
    def test_exact_recorded_outputs(self):
        p=Path(__file__).resolve().parents[1]/'assets/membrane360-examples'
        expected=json.loads((p/'expected-results.json').read_text())
        for key,value in expected.items():
            with self.subTest(fixture=key):
                d=json.loads((p/(key+'.json')).read_text())
                if d['mode']=='screen':r=assess(d['reference'],d['current'],d.get('threshold','0.9'))
                else:r=choose_panel(d['worlds'],d['menu'],d['costs'])
                self.assertEqual(r,value)
