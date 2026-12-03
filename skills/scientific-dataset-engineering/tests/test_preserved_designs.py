"""Regression checks for unchanged source contracts."""
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from structured_split import solve, check_certificate
from audit_finite_design import audit


def example(name):
    return json.loads((ROOT/'examples'/name).read_text())

class PreservedDesigns(unittest.TestCase):
    def test_quarantine_certificate(self):
        x=example('anchored-quarantine.json'); r=solve(x)
        self.assertEqual(r['loss'],3); self.assertTrue(check_certificate(x,r))
        altered=copy.deepcopy(r);altered['loss']+=1
        self.assertFalse(check_certificate(x,altered))
    def test_joint_stratum_coverage(self):
        r=solve(example('coverage-triangle.json'))
        self.assertEqual(r['status'],'OPTIMAL_IN_MODEL'); self.assertEqual(r['feasible_without_new'],0);self.assertEqual(r['new_blocks'],1)
    def test_parity_disconnected_is_unknown(self):
        r=solve(example('source-shortcut.json'))
        self.assertEqual(r['predictions'],[0,None,None])
    def test_categorical_view_distinction(self):
        r=audit(example('leak-design.json'));views=r['splits']['challenge']['views']
        self.assertEqual(views['flow_and_demand']['exact_finite_optimal_error'],'0')
        self.assertEqual(views['flow_only']['exact_finite_optimal_error'],'3/8')
