"""Public synthetic RM1 W04A regressions; no model runs or production changes."""
import importlib.util
import itertools
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / 'skills'
P = ROOT / 'premortem'
S = ROOT / 'spec-driven-development'


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


render = module('w04a_report', P / 'scripts/render_premortem_report.py')
sys.path.insert(0, str(S / 'scripts'))
try:
    import temporal_bridge as bridge
    import refinement_map as refinement
finally:
    sys.path.pop(0)


def example(name):
    return json.loads((S / 'examples' / (name + '.json')).read_text())


def report(**rating):
    return {'title': 'Cutover <review>', 'timestamp': '2026-12-01T00:00:00Z',
            'context': {'what': 'cutover', 'who': 'old clients', 'success': 'no partial activation',
                        'premise': 'Imagine the next two-hour release window failed'},
            'synthesis': {'most_likely_failure': 'undetermined', 'hidden_assumption': 'independent controls'},
            'revised_plan': ['Stage both adapters, activate together'],
            'pre_launch_checklist': ['Replay a failed cutover'],
            'failures': [{'title': 'Coupled capacity', 'story': '8 + 4 > 10',
                          'underlying_assumption': 'shared reserve is independent',
                          'preventive_control': 'reserve capacity before cutoff',
                          'early_warning_signs': ['pending work exceeds remaining capacity'], **rating}]}


class PremortemContract(unittest.TestCase):
    def test_explicit_unknown_and_horizon_preserved_in_both_outputs(self):
        d = report(severity='high', likelihood='unknown')
        render.validate(d)
        h, m = render.render_html(d), render.render_markdown(d)
        for value in (d['context']['premise'], 'unknown', '8 + 4', d['revised_plan'][0]):
            self.assertIn(value, h)
            self.assertIn(value, m)
        self.assertIn('Cutover &lt;review&gt;', h)
        self.assertNotIn('6 months', h)
        self.assertNotIn('6 months', m)

    def test_invalid_explicit_rating_rejected_by_both_renderers(self):
        for value in ('probable', '', None, 3):
            with self.subTest(value=value):
                d = report(severity='high', likelihood=value)
                for fn in (render.validate, render.render_html, render.render_markdown):
                    with self.assertRaises(ValueError):
                        fn(d)

    def test_valid_case_normalization_is_consistent(self):
        d = report(severity=' HIGH ', likelihood='UNKNOWN')
        self.assertIn('severity: high', render.render_html(d))
        self.assertIn('likelihood: unknown', render.render_html(d))
        self.assertIn('**Severity:** high', render.render_markdown(d))
        self.assertIn('**Likelihood:** unknown', render.render_markdown(d))

    def test_legacy_omission_not_misrepresented_as_assessment(self):
        d = report(severity='low')
        for out in (render.render_html(d), render.render_markdown(d)):
            self.assertIn('medium (legacy default; not assessed)', out)

    def test_invalid_explicit_premise_rejected_and_legacy_absence_preserved(self):
        for value in ('', '  ', None, 42):
            with self.subTest(value=value):
                d=report(severity='high', likelihood='unknown')
                d['context']['premise']=value
                for fn in (render.validate, render.render_html, render.render_markdown):
                    with self.assertRaises(ValueError): fn(d)
        d=report(severity='high', likelihood='unknown')
        del d['context']['premise']
        for out in (render.render_html(d), render.render_markdown(d)):
            self.assertIn('6 months from now', out)

    def test_all_explicit_legacy_label_pairs_remain_supported(self):
        for sev, like in itertools.product(('low', 'medium', 'high', 'unknown'), repeat=2):
            d = report(severity=sev, likelihood=like)
            render.validate(d)
            self.assertIn('severity: ' + sev, render.render_html(d))
            self.assertIn('**Likelihood:** ' + like, render.render_markdown(d))


class SpecContract(unittest.TestCase):
    def test_aggregate_response_is_not_per_key_response(self):
        m = example('aggregate-response')
        x = bridge.analyze(m)
        self.assertEqual(x['implementation_spec']['status'], 'HOLDS')
        self.assertEqual(x['spec_to_intent']['status'], 'VIOLATED')
        w = bridge.replay(m, x['spec_to_intent']['witness'])
        self.assertTrue(w['spec'])
        self.assertFalse(w['intent'])
        self.assertTrue(w['justice'])

    def test_bounded_progress_depends_on_declared_recurrence(self):
        m = example('bounded-progress')
        x = bridge.analyze(m)
        self.assertEqual(x['deadlines']['reply']['response_within_edges'], 12)
        self.assertEqual(x['bounded_justice_feasibility']['status'], 'ADMITTED_BOUNDED_TRACE_EXISTS')
        self.assertTrue(bridge.replay(m, x['bounded_justice_feasibility']['witness'])['bounded_justice'])
        del m['justice_windows']
        self.assertEqual(bridge.analyze(m)['deadlines']['reply']['status'], 'QUALITATIVE_ONLY')
        # 4 stages with 2 idle edges and 1 tick each attains 12 subsequent edges.
        w = {'start': 's', 'prefix': [0,1,1,2,3,3,4,5,5,6,7,7,8], 'cycle': [9]}
        m['justice_windows'] = [3]
        self.assertTrue(bridge.replay(m,w)['bounded_justice'])
        self.assertEqual(len(w['prefix'])-1, 12)

    def test_hidden_stutter_can_destroy_liveness(self):
        m = example('hidden-stutter')
        x = refinement.check(m)
        self.assertEqual(x['local_status'], 'LOCAL_STUTTER_STEP_MAP_HOLDS')
        self.assertEqual(x['abstract_intent']['status'], 'HOLDS')
        self.assertEqual(x['projected_concrete_intent']['status'], 'VIOLATED')
        m['concrete']['edges'].pop(2)
        self.assertEqual(refinement.check(m)['projected_concrete_intent']['status'], 'HOLDS')

    def test_impossible_justice_not_substantive_success(self):
        m = {'states':['s'], 'initial':['s'], 'edges':[['s','s',['idle']]],
             'intent':{'responses':[{'id':'reply','trigger':['req'],'response':['ack']}]},
             'justice':[['ack']], 'justice_windows':[2]}
        x = bridge.analyze(m)
        self.assertEqual(x['implementation_intent']['status'], 'NO_ADMITTED_TRACE')
        self.assertEqual(x['bounded_justice_feasibility']['status'], 'NO_BOUNDED_TRACE')

    def test_vacuous_response_does_not_establish_trigger_reachability(self):
        m = {'states':['s'], 'initial':['s'], 'edges':[['s','s',['idle']]],
             'intent':{'responses':[{'id':'reply','trigger':['req'],'response':['ack']}]}}
        x = bridge.analyze(m)
        self.assertEqual(x['implementation_intent']['status'], 'HOLDS')
        self.assertFalse(x['trigger_possible']['intent']['reply'])


class CrossOwnerContract(unittest.TestCase):
    def test_individually_feasible_work_can_exceed_shared_deadline(self):
        # Identical unit jobs, all eligible in a common ten-slot window.
        self.assertLessEqual(8,10)
        self.assertLessEqual(4,10)
        self.assertFalse(any(8+r<=10 for r in [4]))
        # Reserve by cutoff is an explicit premise; otherwise it is unavailable.
        for warning_time, reserve, expected in [(1,2,True),(3,2,False),(1,1,False)]:
            effective = 10 + (reserve if warning_time<=2 else 0)
            self.assertEqual(8+4<=effective,expected)

    def test_activated_partial_cutover_is_not_safe_even_when_all_local_steps_pass(self):
        # Public observation requires both changes, not two independent successes.
        for order in itertools.permutations(('schema','adapter')):
            installed=set(); observed=[]
            for step in order:
                installed.add(step); observed.append(len(installed)==2)
            self.assertEqual(observed,[False,True])
        # Hidden staging then a single publication; both staging orders are safe
        # within this declared visibility model, with abort restoring old state.
        for order in itertools.permutations(('schema','adapter')):
            for abort_after in (0,1,2,None):
                staged=set(); visible={'old'}
                for i,step in enumerate(order):
                    if abort_after==i: break
                    staged.add(step)
                    self.assertEqual(visible,{'old'})
                if abort_after is None:
                    visible=staged.copy()
                    self.assertEqual(visible,{'schema','adapter'})
                else:
                    staged.clear()
                    self.assertEqual(visible,{'old'})

    def test_declared_cutover_safety_checks_consumer_visibility(self):
        m = {'states':['old','half','new'], 'initial':['old'],
             'edges':[['old','half',['stageA','partial_live']],['half','new',['stageB','ack']],['new','new',['idle']]],
             'intent':{'forbidden':['partial_live'], 'responses':[{'id':'cutover','trigger':['stageA'],'response':['ack']}]}}
        bad=bridge.analyze(m)['implementation_intent']
        self.assertEqual(bad['status'],'VIOLATED')
        self.assertFalse(bridge.replay(m,bad['witness'])['intent'])
        m['edges'][0][2]=['stageA']  # stage remains invisible in the declared model
        self.assertEqual(bridge.analyze(m)['implementation_intent']['status'],'HOLDS')
        # A stuck hidden stage would still violate completion even without visibility leak.
        m['edges'].append(['half','half',['idle']])
        self.assertEqual(bridge.analyze(m)['implementation_intent']['status'],'VIOLATED')


if __name__ == '__main__': unittest.main()
