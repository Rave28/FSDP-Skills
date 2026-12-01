#!/usr/bin/env python3
"""Mechanical contract regressions, not language-model behavior tests."""
import copy
import itertools
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from check_return import inspect, InvalidContract, MAX_BYTES

HERE = Path(__file__).resolve().parent
EXAMPLE = HERE.parent / 'examples' / 'nested-return.json'


def fixture():
    return json.loads(EXAMPLE.read_text(encoding='utf-8'))


def proposal(d, mission, obligation, kind='RETURN', **updates):
    goal = d['missions'][mission]['goal']
    p = {'id': 'candidate', 'project_id': d['project_id'],
         'roadmap_revision': d['roadmap_revision'], 'goal': goal,
         'goal_revision': d['goals'][goal]['revision'], 'mission': mission,
         'kind': kind, 'obligation': obligation,
         'obligation_revision': d['obligations'][obligation]['revision']}
    p.update(updates)
    d['proposal'] = p


def codes(report, field):
    return {v['code'] for v in report[field]}


def root_mission(goal='G', role='MAIN'):
    return {'goal': goal, 'role': role, 'parent': None, 'source': 'synthetic root',
            'exit_condition': None, 'exit_state': None, 'return_to': None}


def obligation(mission, state='READY', revision='r1', replacement=None):
    return {'mission': mission, 'revision': revision, 'state': state,
            'replacement': replacement, 'evidence': 'synthetic record'}


def rebind(d, mission, target):
    # Fixture stands for an EXTERNAL explicit reconciliation, not a tool action.
    m = d['missions'][mission]
    o = d['obligations'][target]
    m['return_to'] = {'obligation': target, 'revision_at_capture': o['revision'],
                      'state_at_capture': o['state'],
                      'goal_revision_at_capture': d['goals'][m['goal']]['revision'],
                      'roadmap_revision_at_capture': d['roadmap_revision'],
                      'capture_source': 'synthetic explicit reconciliation'}


class ReturnTests(unittest.TestCase):
    def test_nested_example(self):
        r = inspect(fixture())
        self.assertEqual(r['status'], 'STRUCTURAL_MATCH')
        self.assertEqual([f['mission'] for f in r['return_path']], ['C', 'B'])
        self.assertEqual(r['return_path'][0]['resolved_obligation'], 'lemma')
        self.assertEqual(r['return_path'][1]['resolution'], 'BLOCKED_DECLARED')

    def test_expected_outer_blocker_not_repeated_review(self):
        d = fixture()
        d['missions']['C']['exit_state'] = 'OPEN'
        proposal(d, 'C', 'extend-audit', 'REPAIR')
        r = inspect(d)
        self.assertEqual(r['status'], 'STRUCTURAL_MATCH')
        self.assertFalse(r['review_flags'])

    def test_reached_exit_flags_extension_not_forced_switch(self):
        d = fixture()
        proposal(d, 'C', 'extend-audit', 'EXPLORATORY')
        r = inspect(d)
        self.assertEqual(r['status'], 'REVIEW_REQUIRED')
        self.assertFalse(r['mismatches'])
        self.assertIn('RETURN_REVIEW_DUE', codes(r, 'review_flags'))
        self.assertFalse(r['best_action_selected'])

    def test_cannot_skip_immediate_parent_even_if_root_ready(self):
        d = fixture()
        d['obligations']['proof']['state'] = 'READY'
        proposal(d, 'A', 'proof')
        r = inspect(d)
        self.assertIn('RETURN_BYPASSES_IMMEDIATE_PARENT', codes(r, 'mismatches'))

    def test_wrong_obligation_in_correct_parent(self):
        d = fixture()
        d['obligations']['other-lemma'] = obligation('B')
        proposal(d, 'B', 'other-lemma')
        self.assertIn('RETURN_OBLIGATION_MISMATCH', codes(inspect(d), 'mismatches'))

    def test_early_return_is_review_not_mismatch(self):
        d = fixture()
        d['missions']['C']['exit_state'] = 'OPEN'
        r = inspect(d)
        self.assertEqual(r['status'], 'REVIEW_REQUIRED')
        self.assertFalse(r['mismatches'])
        self.assertIn('EARLY_OR_UNRESOLVED_RETURN_REVIEW', codes(r, 'review_flags'))

    def test_unknown_exit_is_review(self):
        d = fixture()
        d['missions']['C']['exit_state'] = 'UNKNOWN'
        self.assertEqual(inspect(d)['status'], 'REVIEW_REQUIRED')

    def test_parent_completed_or_cancelled_not_repeated(self):
        for state in ('DONE', 'CANCELLED'):
            with self.subTest(state=state):
                d = fixture()
                d['obligations']['lemma']['state'] = state
                d['obligations']['other'] = obligation('B')
                r = inspect(d)
                self.assertEqual(r['return_path'][0]['resolution'], 'RECONCILE_PARENT')
                self.assertEqual(r['return_path'][0]['parent_ready_obligations'], ['other'])
                self.assertIn('RETURN_TARGET_NEEDS_RECONCILIATION', codes(r, 'mismatches'))
                self.assertIn('OBLIGATION_NOT_READY', codes(r, 'mismatches'))

    def test_blocked_return_and_independent_root(self):
        d = fixture()
        d['obligations']['lemma']['state'] = 'BLOCKED'
        d['missions']['R'] = root_mission(role='EXPLORATORY')
        d['obligations']['ready-R'] = obligation('R')
        proposal(d, 'R', 'ready-R', 'EXPLORATORY')
        r = inspect(d)
        self.assertEqual(r['status'], 'REVIEW_REQUIRED')
        self.assertFalse(r['mismatches'])
        self.assertIn('ready-R', r['ready_root_obligations'])

    def test_outer_readiness_change_triggers_comparison(self):
        d = fixture()
        d['obligations']['proof']['state'] = 'READY'
        r = inspect(d)
        self.assertEqual(r['status'], 'REVIEW_REQUIRED')
        self.assertEqual(r['return_path'][1]['changed_bindings'], ['OBLIGATION_STATE'])
        self.assertEqual(r['review_flags'][0]['mission'], 'B')

    def test_nested_outer_exit_not_discharged_by_inner_return(self):
        d = fixture()
        d['missions']['B']['exit_state'] = 'REACHED'
        r = inspect(d)
        self.assertEqual(r['status'], 'REVIEW_REQUIRED')
        self.assertEqual(r['review_flags'][0]['mission'], 'B')

    def test_stale_goal_revision(self):
        d = fixture()
        d['goals']['G']['revision'] = 'g2'
        self.assertIn('STALE_GOAL_REVISION', codes(inspect(d), 'mismatches'))

    def test_stale_project_and_roadmap(self):
        d = fixture()
        d['proposal'].update(project_id='other-project', roadmap_revision='old')
        self.assertTrue({'STALE_PROJECT_ID', 'STALE_ROADMAP_REVISION'} <= codes(inspect(d), 'mismatches'))

    def test_stale_obligation_revision(self):
        d = fixture()
        d['obligations']['lemma']['revision'] = 'l2'
        self.assertIn('STALE_OBLIGATION_REVISION', codes(inspect(d), 'mismatches'))

    def test_current_candidate_still_requires_changed_capture_review(self):
        d = fixture()
        d['obligations']['lemma']['revision'] = 'l2'
        proposal(d, 'B', 'lemma')
        r = inspect(d)
        self.assertFalse(r['mismatches'])
        self.assertEqual(r['status'], 'REVIEW_REQUIRED')
        self.assertIn('OBLIGATION_REVISION', r['return_path'][0]['changed_bindings'])

    def test_resolve_supersession_chain_and_review(self):
        d = fixture()
        d['obligations']['lemma'].update(state='SUPERSEDED', replacement='lemma-v2')
        d['obligations']['lemma-v2'] = obligation('B', 'SUPERSEDED', 'l2', 'lemma-v3')
        d['obligations']['lemma-v3'] = obligation('B', 'READY', 'l3')
        proposal(d, 'B', 'lemma-v3')
        r = inspect(d)
        self.assertEqual(r['return_path'][0]['replacement_path'], ['lemma', 'lemma-v2', 'lemma-v3'])
        self.assertEqual(r['status'], 'REVIEW_REQUIRED')
        self.assertFalse(r['mismatches'])
        rebind(d, 'C', 'lemma-v3')
        self.assertEqual(inspect(d)['status'], 'STRUCTURAL_MATCH')
        self.assertIn('lemma', d['obligations'])

    def test_superseded_old_command_rejected(self):
        d = fixture()
        d['obligations']['lemma'].update(state='SUPERSEDED', replacement='new')
        d['obligations']['new'] = obligation('B')
        self.assertIn('RETURN_OBLIGATION_MISMATCH', codes(inspect(d), 'mismatches'))

    def test_changed_roadmap_can_be_explicitly_reconciled(self):
        d = fixture()
        d['roadmap_revision'] = 'roadmap-4'
        proposal(d, 'B', 'lemma')
        self.assertEqual(inspect(d)['status'], 'REVIEW_REQUIRED')
        rebind(d, 'B', 'proof')
        rebind(d, 'C', 'lemma')
        self.assertEqual(inspect(d)['status'], 'STRUCTURAL_MATCH')

    def test_closed_goal_mismatch_and_deferred_review(self):
        for state, expected in [('CLOSED', 'DECLARED_MISMATCH'), ('DEFERRED', 'REVIEW_REQUIRED'), ('UNKNOWN', 'REVIEW_REQUIRED')]:
            with self.subTest(state=state):
                d = fixture()
                d['goals']['G']['state'] = state
                self.assertEqual(inspect(d)['status'], expected)

    def test_new_priority_independent_goal(self):
        d = fixture()
        d['goals']['G']['state'] = 'DEFERRED'
        d['goals']['H'] = {'revision': 'h1', 'state': 'CURRENT', 'source': 'synthetic owner change'}
        d['missions']['H-root'] = root_mission('H', 'REFINEMENT')
        d['obligations']['methods'] = obligation('H-root')
        proposal(d, 'H-root', 'methods', 'MAIN')
        r = inspect(d)
        self.assertFalse(r['mismatches'])
        self.assertEqual(r['ready_root_obligations'], ['methods'])

    def test_standing_parallel_roots_do_not_create_stack(self):
        d = fixture()
        d['focus'] = 'A'
        d['missions']['R'] = root_mission(role='EXPLORATORY')
        d['obligations']['research'] = obligation('R')
        proposal(d, 'R', 'research', 'EXPLORATORY')
        r = inspect(d)
        self.assertEqual(r['return_path'], [])
        self.assertEqual(r['status'], 'STRUCTURAL_MATCH')

    def test_root_cannot_claim_temporary_return(self):
        d = fixture()
        d['focus'] = 'A'
        self.assertIn('NO_TEMPORARY_RETURN_FRAME', codes(inspect(d), 'mismatches'))

    def test_no_proposal_is_not_completion(self):
        d = fixture()
        d['focus'] = 'A'
        d['proposal'] = None
        r = inspect(d)
        self.assertEqual(r['status'], 'NO_PROPOSAL')
        self.assertFalse(r['best_action_selected'])
        self.assertFalse(r['source_truth_verified'])

    def test_missing_proposal_does_not_hide_due_return(self):
        d = fixture()
        d['proposal'] = None
        self.assertEqual(inspect(d)['status'], 'REVIEW_REQUIRED')

    def test_unknown_proposal_references_diagnostic(self):
        d = fixture()
        d['proposal'].update(goal='missing-goal', mission='missing-mission', obligation='missing-obligation')
        self.assertTrue({'UNKNOWN_PROPOSAL_GOAL', 'UNKNOWN_PROPOSAL_MISSION', 'UNKNOWN_PROPOSAL_OBLIGATION'} <= codes(inspect(d), 'mismatches'))

    def test_structural_match_does_not_establish_authority(self):
        d = fixture()
        before = copy.deepcopy(d)
        r = inspect(d)
        self.assertEqual(d, before)
        for flag in ('authority_verified', 'semantic_alignment_verified', 'source_truth_verified', 'best_action_selected'):
            self.assertIs(r[flag], False)

    def test_invalid_parent_cycle(self):
        d = fixture()
        d['missions']['B']['parent'] = 'C'
        with self.assertRaisesRegex(InvalidContract, 'cycle'):
            inspect(d)

    def test_invalid_replacement_cycle(self):
        d = fixture()
        d['obligations']['lemma'].update(state='SUPERSEDED', replacement='other')
        d['obligations']['other'] = obligation('B', 'SUPERSEDED', 'r1', 'lemma')
        with self.assertRaisesRegex(InvalidContract, 'cycle'):
            inspect(d)

    def test_invalid_cross_mission_replacement(self):
        d = fixture()
        d['obligations']['lemma'].update(state='SUPERSEDED', replacement='proof')
        with self.assertRaisesRegex(InvalidContract, 'cross-mission'):
            inspect(d)

    def test_invalid_missing_replacement(self):
        d = fixture()
        d['obligations']['lemma'].update(state='SUPERSEDED', replacement='absent')
        with self.assertRaises(InvalidContract):
            inspect(d)

    def test_invalid_nonparent_return_target(self):
        d = fixture()
        d['missions']['C']['return_to']['obligation'] = 'proof'
        with self.assertRaisesRegex(InvalidContract, 'immediate parent'):
            inspect(d)

    def test_invalid_cross_goal_return_frame(self):
        d = fixture()
        d['goals']['H'] = {'revision': 'h1', 'state': 'CURRENT', 'source': 'synthetic other goal'}
        d['missions']['C']['goal'] = 'H'
        with self.assertRaisesRegex(InvalidContract, 'cross-goal'):
            inspect(d)

    def test_mixed_malformed_contract_and_stale_proposal(self):
        d = fixture()
        d['proposal']['project_id'] = 'wrong'
        d['obligations']['proof']['state'] = 'IMPOSSIBLE_ENUM'
        with self.assertRaises(InvalidContract):
            inspect(d)

    def test_invalid_schema_version_bool_and_extra_keys(self):
        for update in ({'schema_version': True}, {'extraneous': 1}):
            with self.subTest(update=update):
                d = fixture(); d.update(update)
                with self.assertRaises(InvalidContract):
                    inspect(d)

    def test_exhaustive_single_frame_acceptance_boundary(self):
        # Independent direct predicate for STRUCTURAL_MATCH on one return frame.
        # 3 exit states * 5 captured states * 5 current states * 4 goal states
        # * 2 destination variants * 2 revision variants = 1200 combinations.
        states = ('READY', 'BLOCKED', 'DONE', 'CANCELLED', 'UNKNOWN')
        cases = 0
        for boundary, old, live, gstate, wrong, stale in itertools.product(
                ('OPEN', 'REACHED', 'UNKNOWN'), states, states,
                ('CURRENT', 'DEFERRED', 'CLOSED', 'UNKNOWN'), (False, True), (False, True)):
            d = fixture()
            d['focus'] = 'B'
            d['missions']['B']['exit_state'] = boundary
            d['missions']['B']['return_to']['state_at_capture'] = old
            d['obligations']['proof']['state'] = live
            d['obligations']['alternative'] = obligation('A')
            d['goals']['G']['state'] = gstate
            proposal(d, 'A', 'alternative' if wrong else 'proof')
            if stale:
                d['proposal']['obligation_revision'] = 'stale'
            expected = (boundary == 'REACHED' and old == live == 'READY'
                        and gstate == 'CURRENT' and not wrong and not stale)
            actual = inspect(d)['status'] == 'STRUCTURAL_MATCH'
            self.assertEqual(actual, expected, (boundary, old, live, gstate, wrong, stale))
            cases += 1
        self.assertEqual(cases, 1200)

    def test_cli_invalid_input_precedence_and_duplicates(self):
        d = fixture()
        d['proposal']['project_id'] = 'wrong'
        d['missions']['B']['exit_state'] = 'BAD'
        for raw in (json.dumps(d).encode(), b'{"x":1,"x":2}', b'{"x":NaN}', b'\xff', b' ' * (MAX_BYTES + 1)):
            with tempfile.TemporaryDirectory() as tmp:
                p = Path(tmp) / 'contract.json'; p.write_bytes(raw)
                run = subprocess.run([sys.executable, '-B', str(HERE/'check_return.py'), str(p)], capture_output=True, text=True)
                self.assertEqual(run.returncode, 2, run.stderr)
                self.assertEqual(json.loads(run.stdout)['status'], 'INVALID_INPUT')
                self.assertEqual(p.read_bytes(), raw)

    def test_cli_review_and_match_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / 'c.json'
            for extended, expected in ((False, 0), (True, 1)):
                d = fixture()
                if extended:
                    proposal(d, 'C', 'extend-audit', 'EXPLORATORY')
                raw = json.dumps(d).encode(); p.write_bytes(raw)
                r = subprocess.run([sys.executable, '-B', str(HERE/'check_return.py'), str(p)], capture_output=True, text=True)
                self.assertEqual(r.returncode, expected, r.stderr)
                self.assertEqual(p.read_bytes(), raw)


if __name__ == '__main__':
    unittest.main()
