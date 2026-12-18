"""Regression tests for the optional V1.1 record contract (synthetic data)."""
import copy
import json
from pathlib import Path
import unittest
from check_register import check

BASE = Path(__file__).resolve().parents[1] / 'assets' / 'example_register.json'


def stamp(day, hour=9):
    return f'2026-12-{day:02d}T{hour:02d}:00:00+00:00'


def fixture():
    doc = json.loads(BASE.read_text())
    doc['sources'][0].update(access='inspected', published='2026-12-01', retrieved='2026-12-05',
                             revision_id='r1', title='Synthetic fixture: dated announcement')
    doc['signals'][0].update(status='reported', evidence='moderate')
    doc['strategic_intelligence'] = {
        'version': '1.1',
        'decision_context': [{'decision_id':'D1', 'decision_cutoff':stamp(2),
                              'completion_deadline':stamp(3), 'alternatives':['hold','test']}],
        'evidence_trace': [{'id':'E1','decision_id':'D1','signal_id':'FV1','source_id':'S1',
                            'source_revision_id':'r1','passage':'Synthetic announcement',
                            'scope':'Declared synthetic scenario only','relation':'supports','use':'basis',
                            'published_at':stamp(1),'known_by':stamp(1,10),'verified_at':stamp(1,11),
                            'provenance_group':'fixture-origin','semantic_review':'pending'}],
        'actionability': [{'decision_id':'D1','worlds_scope':'declared_complete',
                           'assumptions':'Illustrative serial pipeline, fixed deadline, complete only for this toy.',
                           'fallback':'Hold and review later.', 'worlds':[
                               {'id':'w1','published_at':stamp(1),'known_by':stamp(1,10),
                                'verified_at':stamp(1,11),'decision_at':stamp(1,12),
                                'remaining_duration_seconds':7200,'completion_at':stamp(1,13)}]}],
        'decision_discriminators': [{'decision_id':'D1','worlds_scope':'declared_complete',
                                     'worlds':[{'id':'w1','interpretation':'Demand unknown','acceptable_actions':['hold','test']},
                                               {'id':'w2','interpretation':'Alternative serves users','acceptable_actions':['hold']}]}],
        'outcomes': [{'id':'K1','decision_id':'D1','denominator_definition':'Ten eligible toy attempts',
                      'measurement_scope':'Synthetic example','source_ids':['S1'],
                      'eligible_count':10,'observed_count':5,'verified_success_count':4,
                      'failure_count':1,'unknown_count':5}]
    }
    return doc


class ExtensionTests(unittest.TestCase):
    def setUp(self):
        self.doc = fixture()
        self.x = self.doc['strategic_intelligence']
    def result(self):
        return check(self.doc)
    def errors(self):
        return self.result()['errors']
    def derived(self):
        return self.result()['advanced']['derived']
    def test_legacy_not_checked(self):
        del self.doc['strategic_intelligence']
        self.assertEqual(self.errors(), [])
        self.assertEqual(self.result()['advanced']['status'], 'NOT_REQUESTED')
    def test_valid_and_semantics_not_certified(self):
        self.assertEqual(self.errors(), [])
        self.assertEqual(self.derived()['evidence'][0]['eligibility'], 'TIMELY')
        self.assertEqual(self.derived()['actionability'][0]['state'], 'TIMELY_IN_DECLARED_WORLDS')
        self.assertEqual(self.result()['advanced']['semantic_validation'], 'NOT_PERFORMED')
        self.assertEqual(self.derived()['evidence'][0]['semantic_review'], 'pending')
    def test_late_basis_rejected(self):
        self.x['evidence_trace'][0].update(published_at=stamp(3),known_by=stamp(3,10),verified_at=stamp(3,11))
        self.assertTrue(any('late basis' in e for e in self.errors()))
        self.assertEqual(self.derived()['evidence'][0]['eligibility'],'LATE')
    def test_later_retrieval_not_original_availability(self):
        self.assertEqual(self.errors(), [])
        self.assertEqual(self.derived()['evidence'][0]['eligibility'], 'TIMELY')
    def test_late_retrospective_retained(self):
        self.x['evidence_trace'][0].update(use='retrospective',published_at=stamp(3),known_by=stamp(3,10),verified_at=stamp(3,11))
        self.assertEqual(self.errors(), [])
        self.assertEqual(self.derived()['evidence'][0]['eligibility'],'LATE')
        self.assertTrue(self.result()['warnings'])
    def test_unknown_clock_not_timely(self):
        self.x['evidence_trace'][0]['verified_at']=None
        self.assertEqual(self.errors(), [])
        self.assertEqual(self.derived()['evidence'][0]['eligibility'],'UNKNOWN')
    def test_known_late_despite_missing_stage(self):
        self.x['evidence_trace'][0].update(known_by=None,verified_at=stamp(3))
        self.assertTrue(any('late basis' in e for e in self.errors()))
    def test_inconsistent_order_even_missing_stage(self):
        self.x['evidence_trace'][0].update(published_at=stamp(2),known_by=None,verified_at=stamp(1))
        self.assertTrue(self.errors())
        self.assertEqual(self.derived()['evidence'][0]['eligibility'],'INCONSISTENT')
    def test_timezone_required(self):
        self.x['evidence_trace'][0]['verified_at']='2026-12-01T11:00:00'
        self.assertTrue(self.errors())
    def test_timezone_equivalence(self):
        self.x['evidence_trace'][0]['verified_at']='2026-12-02T10:00:00+01:00'
        self.assertEqual(self.errors(),[])
        self.assertEqual(self.derived()['evidence'][0]['eligibility'],'TIMELY')
    def test_date_only_clock_is_not_invented(self):
        self.x['decision_context'][0]['decision_cutoff']='2026-12-02'
        self.assertTrue(self.errors())
    def test_legacy_date_probe_warns(self):
        del self.doc['strategic_intelligence']
        self.doc['decisions'][0]['decision_date']='2026-11-30'
        self.assertEqual(self.errors(),[])
        self.assertTrue(any('later publication date' in w for w in self.result()['warnings']))
    def test_conflicting_publication_date_not_cleared(self):
        self.doc['sources'][0]['published']='2026-12-04'
        self.assertEqual(self.errors(),[])
        self.assertEqual(self.derived()['evidence'][0]['eligibility'],'UNKNOWN')
    def test_actual_decision_can_shorten_cutoff(self):
        self.x['decision_context'][0]['decision_at']=stamp(1,10)
        self.assertTrue(any('late basis' in e for e in self.errors()))
    def test_invalid_offsets(self):
        for suffix in ('-00:00','+01:75','+24:00'):
            self.x['evidence_trace'][0]['verified_at']='2026-12-01T11:00:00'+suffix
            self.assertTrue(self.errors())
    def test_empty_worlds(self):
        self.x['actionability'][0]['worlds']=[]
        self.assertTrue(self.errors())
        self.assertNotEqual(self.derived()['actionability'][0]['state'],'TIMELY_IN_DECLARED_WORLDS')
    def test_outcomes_without_source_not_field_proof(self):
        self.x['outcomes'][0]['source_ids']=[]
        self.assertEqual(self.errors(),[])
        self.assertTrue(any('no linked outcome source' in w for w in self.result()['warnings']))
    def test_no_trace_for_linked_source_warns(self):
        self.x['evidence_trace']=[]
        self.assertEqual(self.errors(),[])
        self.assertTrue(any('no trace' in w for w in self.result()['warnings']))
    def test_mismatched_source_link(self):
        s=copy.deepcopy(self.doc['sources'][0]);s.update(id='S2');self.doc['sources'].append(s)
        self.x['evidence_trace'][0]['source_id']='S2'
        self.assertTrue(self.errors())
    def test_revision_mismatch(self):
        self.x['evidence_trace'][0]['source_revision_id']='r2'
        self.assertTrue(self.errors())
    def test_declared_semantic_mismatch(self):
        self.x['evidence_trace'][0].update(semantic_review='mismatch',review_note='Wrong product.')
        self.assertTrue(any('semantic mismatch' in e for e in self.errors()))
    def test_reviewed_not_checker_semantics(self):
        self.x['evidence_trace'][0].update(semantic_review='reviewed',review_note='Analyst checked the passage.')
        self.assertEqual(self.errors(),[])
        self.assertEqual(self.result()['advanced']['semantic_validation'],'NOT_PERFORMED')
    def test_shared_origin_diagnostic(self):
        s=copy.deepcopy(self.doc['sources'][0]);s.update(id='S2',revision_id='r2');self.doc['sources'].append(s)
        self.doc['signals'][0]['sources'].append('S2')
        t=copy.deepcopy(self.x['evidence_trace'][0]);t.update(id='E2',source_id='S2',source_revision_id='r2');self.x['evidence_trace'].append(t)
        self.assertTrue(any('shared provenance' in w for w in self.result()['warnings']))
    def test_joint_worlds_not_guaranteed(self):
        world=copy.deepcopy(self.x['actionability'][0]['worlds'][0]);world.update(id='w2',remaining_duration_seconds=None,completion_at=stamp(4))
        self.x['actionability'][0]['worlds'].append(world)
        self.assertEqual(self.errors(),[])
        self.assertEqual(self.derived()['actionability'][0]['state'],'LATE_IN_AT_LEAST_ONE_WORLD')
    def test_inconsistent_claimed_aggregate_rejected(self):
        a=self.x['actionability'][0];a['worlds'][0].update(completion_at=stamp(4),remaining_duration_seconds=None)
        a['claimed_state']='TIMELY_IN_DECLARED_WORLDS'
        self.assertTrue(self.errors())
    def test_illustrative_worlds_not_universal(self):
        self.x['actionability'][0]['worlds_scope']='examples_only'
        self.assertEqual(self.derived()['actionability'][0]['state'],'SAMPLED_TIMELY_ONLY')
    def test_missing_completion_unknown(self):
        self.x['actionability'][0]['worlds'][0].update(completion_at=None,remaining_duration_seconds=None)
        self.assertEqual(self.derived()['actionability'][0]['state'],'UNKNOWN')
    def test_serial_duration_conflict(self):
        self.x['actionability'][0]['worlds'][0]['remaining_duration_seconds']=60
        self.assertTrue(self.errors())
    def test_negative_or_bool_duration_rejected(self):
        for duration in (-1,True,1.5):
            self.x['actionability'][0]['worlds'][0]['remaining_duration_seconds']=duration
            self.assertTrue(self.errors())
    def test_completion_before_decision_rejected(self):
        self.x['actionability'][0]['worlds'][0].update(completion_at=stamp(1,11),remaining_duration_seconds=None)
        self.assertTrue(self.errors())
    def test_fixed_deadline_conflict(self):
        self.x['actionability'][0]['worlds'][0]['deadline']=stamp(4)
        self.assertTrue(self.errors())
    def test_unknown_cutoff_no_certainty(self):
        self.x['decision_context'][0]['decision_cutoff']=None
        self.assertEqual(self.derived()['evidence'][0]['eligibility'],'UNKNOWN')
        self.assertEqual(self.derived()['actionability'][0]['state'],'UNKNOWN')
    def test_common_action(self):
        self.assertEqual(self.derived()['discriminators'][0]['common_actions'],['hold'])
    def test_no_common_action(self):
        self.x['decision_discriminators'][0]['worlds'][0]['acceptable_actions']=['test']
        self.assertEqual(self.derived()['discriminators'][0]['common_actions'],[])
    def test_unknown_action_set(self):
        self.x['decision_discriminators'][0]['worlds'][0]['acceptable_actions']=None
        self.assertIsNone(self.derived()['discriminators'][0]['common_actions'])
    def test_outcome_bounds(self):
        self.assertEqual(self.derived()['outcomes'][0]['fraction_bounds'],['2/5','9/10'])
    def test_observed_but_unclassified_allowed(self):
        self.x['outcomes'][0]['observed_count']=8
        self.assertEqual(self.errors(),[])
        self.assertEqual(self.derived()['outcomes'][0]['fraction_bounds'],['2/5','9/10'])
    def test_invalid_counts(self):
        self.x['outcomes'][0]['unknown_count']=0
        self.assertTrue(self.errors())
        self.assertIsNone(self.derived()['outcomes'][0]['fraction_bounds'])
    def test_zero_denominator_unknown(self):
        for k in ['eligible_count','observed_count','verified_success_count','failure_count','unknown_count']:
            self.x['outcomes'][0][k]=0
        self.assertEqual(self.errors(),[])
        self.assertIsNone(self.derived()['outcomes'][0]['fraction_bounds'])
    def add_revision(self):
        s=copy.deepcopy(self.doc['sources'][0]);s.update(id='S2',revision_id='r2');self.doc['sources'].append(s)
        self.x['revision_links']=[{'id':'R1','predecessor_source_id':'S1','successor_source_id':'S2',
                                  'semantic_change':'Metric definition changed','review_state':'pending',
                                  'metric_comparability':'incomparable'}]
    def test_revision_impact(self):
        self.add_revision()
        self.assertEqual(self.errors(),[])
        self.assertEqual(self.derived()['revision_impact'][0]['linked_signals'],['FV1'])
        self.assertEqual(self.derived()['revision_impact'][0]['linked_decisions'],['D1'])
    def test_revision_cycle(self):
        self.add_revision();r=copy.deepcopy(self.x['revision_links'][0]);r.update(id='R2',predecessor_source_id='S2',successor_source_id='S1');self.x['revision_links'].append(r)
        self.assertTrue(any('cycle' in e for e in self.errors()))
    def test_omitted_affected_claim(self):
        self.add_revision();self.x['revision_links'][0]['affected_claims']=[]
        self.assertTrue(self.errors())
    def test_bridge_requires_basis(self):
        self.add_revision();self.x['revision_links'][0]['metric_comparability']='bridge_documented'
        self.assertTrue(self.errors())
    def test_malformed_extensions(self):
        for extension in (None, [], {'version':'9.9'}, {'version':'1.1','evidence_trace':[{}]}, {'version':'1.1','actionability':[{'decision_id':[]}]}):
            self.doc['strategic_intelligence']=extension
            self.assertTrue(self.errors())
    def test_empty_extension_no_success_claim(self):
        self.doc['strategic_intelligence']={'version':'1.1'}
        self.assertEqual(self.errors(),[])
        self.assertEqual(self.result()['advanced']['status'],'NO_RECORDS')
    def test_malformed_base_does_not_crash_extension(self):
        self.doc['signals'][0]['sources']=[{}]
        self.assertTrue(self.errors())
        self.assertEqual(self.result()['advanced']['status'],'BLOCKED_BASE_ERRORS')


if __name__ == '__main__':
    unittest.main()
