"""Public synthetic producer/consumer checks. No real field evidence."""
import copy
import unittest
import sys
from pathlib import Path
from fractions import Fraction as Q
ROOT=Path(__file__).resolve().parents[2]/'skills'
for name in ('metrology-and-measurement-design','signal-inverse-operator-design','simulation-to-field-admission'):
    sys.path.insert(0,str(ROOT/name/'scripts'))
from test_joint_field_packet import fixture
from field_measurements import sha
from joint_field_packet import build
from hard_target import solve_packet,conditional_range,digest
from field_claim_gate import assess


def model(packet):
    return {'operator_id':'two-depth-readings','revision':'r1','row_ids':['o1','o2'],'row_quantity':'depth','row_unit':'mm','target_id':'gap','target_unit':'mm','operator':[[1,0],[0,1]],'target':[-1,1],'packet_sha256':packet['sha256']}


def solve(packet,m=None,expected=None):
    return solve_packet({'packet':packet,'expected_packet_sha256':expected or packet['sha256'],'model':m or model(packet)})


def claim(result,packet,m,comparison='>',threshold='6/5'):
    expected={'packet_sha256':packet['sha256'],'model_sha256':digest(m),'target_id':m['target_id'],'target_unit':m['target_unit'],'cutoff':packet['body']['cutoff'],'evidence_kind':'SYNTHETIC','result_sha256':result['sha256']}
    return assess({'claim_id':'gap-threshold','result':result,'expected':expected,'comparison':comparison,'threshold':threshold})


class BridgeTests(unittest.TestCase):
    def test_same_margins_shared_factor_changes_decision(self):
        a,b=build(fixture()),build(fixture(False))
        self.assertEqual([r['hard_radius'] for r in a['body']['rows']],[r['hard_radius'] for r in b['body']['rows']])
        ra,rb=solve(a),solve(b)
        self.assertEqual(ra['body']['interval'],['13/10','17/10'])
        self.assertEqual(rb['body']['interval'],['-7/10','37/10'])
        self.assertEqual(claim(ra,a,model(a))['decision'],'SUPPORTED_CONDITIONAL')
        self.assertEqual(claim(rb,b,model(b))['decision'],'UNRESOLVED_THRESHOLD')
        self.assertEqual(claim(ra,a,model(a))['field_status'],'SIMULATION_ONLY')
    def test_wrong_row_order_even_when_packet_pinned(self):
        p=build(fixture()); m=model(p); m['row_ids'].reverse()
        with self.assertRaises(ValueError):solve(p,m)
    def test_calibration_changed_requires_new_independent_pin(self):
        p=build(fixture()); x=fixture();x['calibrations'][0]['offset']='-2'
        for m in x['mappings']:m['calibration_sha256']=sha(x['calibrations'][0])
        q=build(x)
        with self.assertRaises(ValueError):solve(q,expected=p['sha256'])
    def test_loading_term_conflict_even_if_resigned(self):
        p=build(fixture()); col=next(f for f in p['body']['factors'] if f['id']=='common-reference');col['loadings'][1]='-1';p['sha256']=digest(p['body'])
        with self.assertRaises(ValueError):solve(p)
    def test_wrong_model_at_claim_boundary(self):
        p=build(fixture()); r=solve(p); m=model(p);m['revision']='r2'
        self.assertEqual(claim(r,p,m)['decision'],'HOLD_BINDING_MISMATCH')
    def test_threshold_equality(self):
        p=build(fixture()); r=solve(p)
        self.assertEqual(claim(r,p,model(p),'>','13/10')['decision'],'UNRESOLVED_THRESHOLD')
        self.assertEqual(claim(r,p,model(p),'>=','13/10')['decision'],'SUPPORTED_CONDITIONAL')
    def test_independent_analytic_interval_oracle(self):
        # Exact scalar intersections: independent coordinate box, nonnegative gain.
        for a in (1,2):
            for b in (1,3):
                for y in (-3,0,2,5):
                    for r in (0,1,2):
                        lo=max(Q(-1,a),Q(y-r,b));hi=min(Q(1,a),Q(y+r,b))
                        result=conditional_range([[a],[b]],[1],[0,y],[[1,0],[0,r]])
                        if lo>hi:self.assertEqual(result['status'],'INCONSISTENT_RECORD')
                        else:self.assertEqual(list(map(Q,result['interval'])),[lo,hi])
    def test_factor_reversal_is_distinct_declared_model(self):
        x=fixture();x['mappings'][1]['terms']['reference']['sign']=-1;p=build(x);r=solve(p)
        self.assertEqual(r['body']['interval'],['-7/10','37/10'])
