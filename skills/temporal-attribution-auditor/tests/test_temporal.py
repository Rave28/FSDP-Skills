import copy
import itertools
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from temporal_projection import audit


def evidence(inspection='OPENED', admitted=True):
    return dict(locator='fixture/source', revision='v1', inspection=inspection, admitted=admitted)


def event(i, lo, hi, kind='event', **extras):
    return dict(id=i, kind=kind, window=[lo, hi], evidence=evidence(), **extras)


def relation(i, a, b, lo, hi=None):
    return dict(id=i, before=a, after=b, min=lo, max=hi, evidence=evidence())


def requirement(i, a, b, lo=1, hi=None, **extras):
    return dict(id=i, before=a, after=b, min=lo, max=hi, kind='ORDER', reason='fixture condition', **extras)


def record(events=None, relations=None, requirements=None):
    return dict(claim='fixture claim', clock='declared integer seconds', events=events if events is not None else [event('a', 0, 4), event('b', 0, 4)], relations=relations or [], requirements=requirements if requirements is not None else [requirement('r', 'a', 'b')])


class TemporalTests(unittest.TestCase):
    def test_clear_order(self):
        r = audit(record([event('a', 0, 1), event('b', 2, 3)]))
        self.assertEqual(r['verdict'], 'ORDER_SUPPORTED')
        self.assertEqual(r['requirements'][0]['lag_bounds'], [1, 3])

    def test_clear_reverse(self):
        self.assertEqual(audit(record([event('a', 3, 4), event('b', 0, 1)]))['verdict'], 'ORDER_CONTRADICTED')

    def test_same_tick_strict(self):
        self.assertEqual(audit(record([event('a', 2, 2), event('b', 2, 2)]))['verdict'], 'ORDER_CONTRADICTED')

    def test_same_tick_nonstrict(self):
        self.assertEqual(audit(record([event('a', 2, 2), event('b', 2, 2)], requirements=[requirement('r', 'a', 'b', 0)]))['verdict'], 'ORDER_SUPPORTED')

    def test_ambiguous_has_both_witnesses(self):
        r = audit(record())
        self.assertEqual(r['verdict'], 'ORDER_AMBIGUOUS')
        self.assertGreaterEqual(r['satisfying_schedule']['b']-r['satisfying_schedule']['a'], 1)
        self.assertLess(r['violating_schedule']['b']-r['violating_schedule']['a'], 1)

    def test_individual_possible_joint_impossible(self):
        r = audit(record([event(x, 0, 2) for x in 'abc'], requirements=[requirement('ab','a','b',2), requirement('bc','b','c',2)]))
        self.assertEqual([x['verdict'] for x in r['requirements']], ['ORDER_AMBIGUOUS']*2)
        self.assertEqual(r['verdict'], 'JOINT_ORDER_CONTRADICTED')
        self.assertIsNone(r['satisfying_schedule'])

    def test_inconsistent_baseline_not_refutation(self):
        r = audit(record(relations=[relation('ab','a','b',1), relation('ba','b','a',1)]))
        self.assertEqual(r['verdict'], 'INCONSISTENT_EVIDENCE')

    def test_shared_clock_relative_evidence(self):
        r = audit(record([event('a', None, None),event('b', None, None)], [relation('known','a','b',3,3)]))
        self.assertEqual(r['verdict'], 'ORDER_SUPPORTED')
        self.assertEqual(r['requirements'][0]['lag_bounds'], [3,3])

    def test_unavailable_clock_without_relative_evidence(self):
        r = audit(record([event('a', None,None),event('b',None,None)]))
        self.assertEqual(r['verdict'], 'TIME_UNAVAILABLE')
        self.assertEqual(r['requirements'][0]['lag_bounds'], [None,None])

    def test_upper_lag_requirement(self):
        r=audit(record([event('a',0,0),event('b',4,4)],requirements=[requirement('r','a','b',None,3)]))
        self.assertEqual(r['verdict'],'ORDER_CONTRADICTED')

    def test_transitive_lag(self):
        r=audit(record([event(x,None,None) for x in 'abc'],[relation('ab','a','b',1,2),relation('bc','b','c',2,3)], [requirement('ac','a','c',3,5)]))
        self.assertEqual(r['requirements'][0]['lag_bounds'],[3,5])
        self.assertEqual(r['verdict'],'ORDER_SUPPORTED')

    def test_unadmitted_observation_excluded(self):
        r=record([event('a',0,0),event('b',1,1)])
        r['events'][0]['evidence']['admitted']=False
        v=audit(r)
        self.assertNotEqual(v['verdict'],'ORDER_SUPPORTED')
        self.assertIn('a',v['excluded_observations'])

    def test_reported_input_marked_conditional(self):
        r=record([event('a',0,0),event('b',1,1)])
        r['events'][0]['evidence']['inspection']='REPORTED_ONLY'
        v=audit(r)
        self.assertEqual(v['verdict'],'ORDER_SUPPORTED')
        self.assertIn('a',v['reported_admitted'])

    def test_uninspected_cannot_be_admitted(self):
        r=record();r['events'][0]['evidence']['inspection']='UNINSPECTED'
        with self.assertRaises(ValueError): audit(r)

    def test_unadmitted_relation_not_used(self):
        r=record(relations=[relation('ab','a','b',3,3)])
        r['relations'][0]['evidence']['admitted']=False
        self.assertEqual(audit(r)['verdict'],'ORDER_AMBIGUOUS')

    def test_input_not_mutated(self):
        r=record();old=copy.deepcopy(r);audit(r);self.assertEqual(r,old)

    def test_no_requirements_not_vacuous(self):
        with self.assertRaises(ValueError):audit(record(requirements=[]))

    def test_duplicate_identity(self):
        with self.assertRaises(ValueError):audit(record([event('a',0,1),event('a',0,2)]))

    def test_bad_window(self):
        with self.assertRaises(ValueError):audit(record([event('a',2,1),event('b',0,2)]))

    def test_boolean_timestamp_not_tick(self):
        with self.assertRaises(ValueError):audit(record([event('a',False,1),event('b',0,2)]))

    def test_missing_reference(self):
        with self.assertRaises(ValueError):audit(record(requirements=[requirement('r','a','missing')]))

    def test_no_unstated_clock(self):
        r=record();r['clock']=''
        with self.assertRaises(ValueError):audit(r)

    def test_exhaustive_small_domain(self):
        windows=[(0,0),(0,1),(0,2),(1,2),(2,2)]
        for wa,wb,wc in itertools.product(windows,repeat=3):
            for req in [(1,1),(2,1),(0,0)]:
                events=[event(k,*w) for k,w in zip('abc',(wa,wb,wc))]
                r=audit(record(events, requirements=[requirement('ab','a','b',req[0]),requirement('bc','b','c',req[1])]))
                schedules=list(itertools.product(*(range(lo,hi+1) for lo,hi in (wa,wb,wc))))
                flags=[b-a>=req[0] and c-b>=req[1] for a,b,c in schedules]
                self.assertEqual(r['verdict']=='ORDER_SUPPORTED',all(flags))
                self.assertEqual(r['verdict'] in ('ORDER_CONTRADICTED','JOINT_ORDER_CONTRADICTED'),not any(flags))
                for key, expected in [('satisfying_schedule',True),('violating_schedule',False)]:
                    w=r[key]
                    if w is not None:
                        a,b,c=(w[k] for k in 'abc')
                        self.assertIn((a,b,c),schedules)
                        self.assertEqual(b-a>=req[0] and c-b>=req[1],expected)


class AsOfTests(unittest.TestCase):
    def scenario(self,kind='availability',revision='r2',consumer='team-a',t=3):
        info={'id':'report','revision':revision,'consumer':consumer}
        events=[event('release',t,t,kind,information=info),event('decision',2,2,'decision',consumer='team-a')]
        req=requirement('available','release','decision',0)
        req.update(kind='AS_OF',information={'id':'report','revision':'r2','consumer':'team-a'})
        return record(events,requirements=[req])

    def test_late_revision(self):
        self.assertEqual(audit(self.scenario())['verdict'],'ORDER_CONTRADICTED')

    def test_early_revision(self):
        self.assertEqual(audit(self.scenario(t=1))['verdict'],'ORDER_SUPPORTED')

    def test_publication_not_access(self):
        self.assertEqual(audit(self.scenario(kind='publication',t=1))['verdict'],'BINDING_UNRESOLVED')

    def test_effective_date_not_access(self):
        self.assertEqual(audit(self.scenario(kind='effective',t=1))['verdict'],'BINDING_UNRESOLVED')

    def test_old_revision_not_new(self):
        self.assertEqual(audit(self.scenario(revision='r1',t=1))['verdict'],'BINDING_UNRESOLVED')

    def test_other_consumer_not_access(self):
        self.assertEqual(audit(self.scenario(consumer='team-b',t=1))['verdict'],'BINDING_UNRESOLVED')

    def test_decision_consumer_binding(self):
        r=self.scenario(t=1);r['events'][1]['consumer']='team-b'
        self.assertEqual(audit(r)['verdict'],'BINDING_UNRESOLVED')

    def test_asof_requires_nonnegative_lag(self):
        r=self.scenario();r['requirements'][0]['min']=-1
        with self.assertRaises(ValueError):audit(r)

    def test_mismatched_asof_preserves_independent_refutation(self):
        r=self.scenario(revision='r1',t=3)
        r['requirements'].append(requirement('independent','release','decision',1))
        self.assertEqual(audit(r)['verdict'],'ORDER_CONTRADICTED')

    def test_cli_example(self):
        cmd=[sys.executable,'-B',str(ROOT/'scripts/temporal_projection.py'),str(ROOT/'examples/temporal-case.json')]
        result=subprocess.run(cmd,capture_output=True,text=True,check=True)
        self.assertEqual(json.loads(result.stdout)['verdict'],'JOINT_ORDER_CONTRADICTED')

if __name__=='__main__':unittest.main()
