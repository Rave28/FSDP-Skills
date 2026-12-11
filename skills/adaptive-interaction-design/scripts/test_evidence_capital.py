"""Regression tests for role, reserve/Studio composition and independent current constraints."""
import copy, json, unittest
from pathlib import Path
import cognitive_workspace as cw
from current_constraints import receive_for_constraints
from test_cognitive_workspace import fixture, fact
from evidence_capital import role_passport, reserve_fragment, compose_reserve

ROOT = Path(__file__).resolve().parents[1]


def role_record():
    return {'schema': 1, 'result_revision': 'fixed-model-r1', 'target_contract': 'retrospective-check',
            'role': 'record_disjoint', 'lineage_complete_for_role': True,
            'exposure_complete_for_role': True, 'exposed_groups': ['A'],
            'registry': {'a': {'revision': 'a1', 'groups': ['A'], 'admitted': True},
                         'b': {'revision': 'b1', 'groups': ['B'], 'admitted': True},
                         'copy-a': {'revision': 'a1', 'groups': ['A'], 'admitted': True}},
            'development': [{'id': 'a', 'revision': 'a1'}],
            'evaluation': [{'id': 'b', 'revision': 'b1'}]}


def workspace():
    s = fixture()
    m = json.loads((ROOT/'references/evidence-reserve-example.json').read_text())
    s['facts']['reserve_menu'] = fact({'unit': 'declared-effort-unit', 'model': m}, kind='domain_premise')
    return s


class EvidenceCapitalTests(unittest.TestCase):
    def test_role_is_scoped_not_independence(self):
        m = role_record(); r = role_passport(m)
        self.assertEqual(r['status'], 'DECLARED_RECORD_DISJOINT')
        self.assertEqual(r['statistical_independence'], 'NOT_ESTABLISHED')
        self.assertEqual(r['prospective_blind_validation'], 'NOT_ESTABLISHED')
        self.assertEqual(r['input_sha256'], cw.digest(m))
        self.assertEqual(r['external_effects'], 'NONE')

    def test_selection_exposure_changes_role_without_changing_curve(self):
        m = role_record(); m['development'] += m['evaluation']; m['result_revision'] = 'selection-r2'
        r = role_passport(m)
        self.assertEqual(r['status'], 'ROLE_CONFLICT'); self.assertEqual(r['record_overlap'], ['b'])

    def test_group_role_cannot_be_established_by_distinct_record_ids(self):
        m = role_record(); m['role'] = 'group_unexposed'; m['evaluation'] = [{'id': 'copy-a', 'revision': 'a1'}]
        r = role_passport(m); self.assertEqual(r['record_overlap'], []); self.assertEqual(r['group_overlap'], ['A']); self.assertEqual(r['status'], 'ROLE_CONFLICT')

    def test_unknown_or_wrong_record_revision_holds(self):
        for key, value in [('lineage_complete_for_role', False), ('evaluation', []), ('evaluation', [{'id': 'b', 'revision': 'wrong'}])]:
            m = role_record(); m[key] = value; self.assertEqual(role_passport(m)['status'], 'HOLD')
        m = role_record(); m['registry']['b']['admitted'] = False; self.assertEqual(role_passport(m)['status'], 'HOLD')
        m = role_record(); m['role'] = 'group_unexposed'; m['exposure_complete_for_role'] = False; self.assertEqual(role_passport(m)['status'], 'HOLD')

    def test_fragment_preserves_policy_and_never_acquires(self):
        s = workspace(); p = reserve_fragment(s, 'reserve_menu', 'r', 'now', 'future')
        self.assertEqual(p['analysis']['observed']['minimum_worst_cost'], 5)
        self.assertEqual(p['analysis']['blind']['minimum_worst_cost'], 10)
        self.assertEqual(p['planning']['model']['costs']['r:policy:D'], 5)
        self.assertEqual(p['planning']['model']['routes']['future'], [['r:policy:C0'], ['r:policy:D']])
        self.assertEqual(p['planning']['target_contracts']['future']['unit'], 'declared-effort-unit')
        self.assertEqual(p['admission'], 'PLAN_ONLY'); self.assertEqual(p['external_effects'], 'NONE')
        self.assertNotIn('actual_measurement', p['planning']['target_contracts'])
        self.assertTrue(all(len(panel) == 1 for panel in p['planning']['model']['panels']))

    def test_composition_preserves_original_and_never_infers_joint_menu(self):
        s = workspace(); before = cw.digest(s)
        w = compose_reserve(s, 'reserve_menu', 'r', 'now', 'future')['workspace']
        self.assertEqual(cw.digest(s), before); self.assertEqual(w['effects'], s['effects']); self.assertEqual(w['claims'], s['claims'])
        self.assertEqual(cw.plan(w, ['now', 'future'], 5)['minimum_full_cost'], 5)
        self.assertIsNone(cw.plan(w, ['T', 'future'], 100)['minimum_full_cost'])
        self.assertEqual(cw.plan(w, ['T'], 100)['minimum_full_cost'], cw.plan(s, ['T'], 100)['minimum_full_cost'])

    def test_explicit_joint_panels_only(self):
        s = workspace(); old = s['planning']['model']['panels'][0]
        w = compose_reserve(s, 'reserve_menu', 'r', 'now', 'future', joint_panels=[old + ['r:policy:D']])['workspace']
        self.assertEqual(cw.plan(w, ['T', 'now', 'future'], 100)['minimum_full_cost'], 10)
        with self.assertRaises(ValueError):compose_reserve(s, 'reserve_menu', 'r', 'now', 'future', joint_panels=[['r:now:C0', 'r:policy:D']])
        with self.assertRaises(ValueError):compose_reserve(s, 'reserve_menu', 'r', 'now', 'future', joint_panels=[['nonexistent', 'r:policy:D']])

    def test_current_cap_and_intent_are_independent(self):
        s = compose_reserve(workspace(), 'reserve_menu', 'r', 'now', 'future')['workspace']; p = cw.prepare(s, ['now', 'future'], 10)
        for cap in (5, 7, 12):self.assertTrue(receive_for_constraints(p,p,s,['future','now'],cap)['valid'])
        for cap in (None, 4, True, '5'):self.assertFalse(receive_for_constraints(p,p,s,['future','now'],cap)['valid'])
        self.assertFalse(receive_for_constraints(p,p,s,['now'],100)['valid'])
        t = copy.deepcopy(s); t['facts']['language']['value']='fr'; self.assertTrue(receive_for_constraints(p,p,t,['now','future'],5)['valid'])
        t['facts']['reserve_menu']['value']['model']['worlds'][0]['observation']='changed'; self.assertFalse(receive_for_constraints(p,p,t,['now','future'],100)['valid'])
        self.assertTrue(cw.plan(t,['T'],100)['full_within_budget'])

    def test_missing_support_or_namespace_collision_is_not_silent(self):
        s = workspace(); s['facts']['reserve_menu']['status']='unadmitted'
        with self.assertRaises(ValueError):reserve_fragment(s,'reserve_menu','r','now','future')
        s = workspace(); ref = cw.fact_ref(s,'a'); s['facts']['a']['value']=3
        with self.assertRaises(ValueError):reserve_fragment(s,'reserve_menu','r','now','future',supporting_refs=[ref])
        with self.assertRaises(ValueError):compose_reserve(s,'reserve_menu','r','T','future')

    def test_unknown_future_menu_does_not_erase_history(self):
        s = workspace(); s['facts']['reserve_menu']['value']['model']['current_menu']=[]
        w = compose_reserve(s,'reserve_menu','r','now','future')['workspace']
        self.assertIsNone(cw.plan(w,['now','future'],100)['minimum_full_cost'])
        self.assertEqual(cw.project(w)['x']['status'],'SUPPORTED')

if __name__ == '__main__': unittest.main()
