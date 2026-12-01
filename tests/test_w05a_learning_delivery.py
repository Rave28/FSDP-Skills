"""Exact offered-model and artifact contrasts; not learner trials or writing scores."""
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import unittest
from itertools import combinations
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1] / 'skills'


def load(owner, name):
    p = ROOT / owner / 'scripts' / (name + '.py')
    sys.path.insert(0, str(p.parent))
    try:
        spec = importlib.util.spec_from_file_location('w05a_' + name, p)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    finally:
        sys.path.pop(0)


reserve = load('adaptive-diagnostic-learning', 'assessment_reserve')
evidence = load('adaptive-diagnostic-learning', 'transfer_evidence')
course = load('curriculum-and-training-design', 'curriculum_delivery')
locale = load('multilingual-localization-terminology', 'localize')
visual = load('visual-explanation-and-info-design', 'paired_counts')
A = ROOT / 'adaptive-diagnostic-learning/examples'
C = ROOT / 'curriculum-and-training-design/examples'
L = ROOT / 'multilingual-localization-terminology/examples'
W = ROOT / 'human-writing-craft'


def read(p):
    return json.loads(p.read_text())


def extracted_rows(p):
    pattern = r'^- `([A-Z]\d+)` \| (\d+) \| (\d+) \| ([^|]+) \| ([^\n]+)$'
    return [(k, int(v), int(known), event.strip(), {'سحب': 'RETRACT'}.get(value.strip(), value.strip()))
            for k, v, known, event, value in re.findall(pattern, p.read_text(), re.M)]


def evaluate(rows, cutoff, expected):
    # Independent exercise-specific reference. Revisions are whole states.
    states = {}
    for key in expected:
        versions = {}
        for k, v, known, event, value in rows:
            if k == key and known <= cutoff:
                versions.setdefault(v, set()).add((event, value))
        if not versions:
            states[key] = ('UNKNOWN', None)
            continue
        if set(versions) != set(range(1, max(versions) + 1)) or any(len(s) != 1 for s in versions.values()):
            states[key] = ('UNRESOLVED', None)
            continue
        event, value = next(iter(versions[max(versions)]))
        if value == 'RETRACT':
            states[key] = ('RETRACTED', None)
        elif not 0 <= int(event) < 10:
            states[key] = ('OUTSIDE', None)
        else:
            states[key] = ('ACTIVE', int(value))
    return sum(v for s, v in states.values() if s == 'ACTIVE'), all(s in ('ACTIVE', 'OUTSIDE') for s, _ in states.values()), states


class LearningDelivery(unittest.TestCase):
    def test_reserve_assessment_family_not_just_discriminate(self):
        x = read(A / 'assessment-reserve.json')
        r = reserve.solve(x)
        self.assertEqual(r['policy']['probe'], 'oral')
        self.assertEqual(r['worst_probes'], 1)
        for leaf in r['policy']['branches'].values():
            self.assertFalse(set(leaf['pair']) & set(leaf['exposed_after_lesson']))
        x['pair_mode'] = 'fixed'
        self.assertEqual(reserve.solve(x)['status'], 'NO_POLICY_WITHIN_HORIZON')
        x['pair_mode'] = 'adaptive'
        x['initial_exposed'] = ['F3']
        self.assertEqual(reserve.solve(x)['status'], 'NO_POLICY_WITHIN_HORIZON')
        x['history_complete'] = False
        self.assertEqual(reserve.solve(x)['status'], 'UNRESOLVED_EXPOSURE_HISTORY')

    def test_restored_workshop_exact_routes_and_materials(self):
        p = C / 'revision-workshop'
        x = read(p / 'course.json')
        r = course.plan(x)
        self.assertEqual(r['status'], 'PLANNED_COMMON_PAIR')
        self.assertEqual((r['immediate_family'], r['delayed_family']), ('F4', 'F5'))
        for rid, route in r['routes'].items():
            lang = rid.rsplit('-', 1)[1]
            acts = route['activities']
            self.assertEqual(sum(a['end']-a['start'] for a in acts if a['session']==0), 70 if rid.startswith('novice') else 36)
            self.assertEqual(acts[-1]['end']-acts[-1]['start'], 12)
            self.assertGreaterEqual(acts[-1]['start']-acts[-2]['end'], x['min_delay'])
            for a in acts:
                for name in a['materials']:
                    f = p / name.replace('{locale}', lang).split('#')[0]
                    self.assertTrue(f.is_file())
                    self.assertNotIn('instructor', f.name)
        x['routes'][2]['exposed'].append('F4')  # Same family in another language.
        r = course.plan(x)
        self.assertEqual((r['immediate_family'], r['delayed_family']), ('F5', 'F6'))
        x['routes'][2]['exposed'].append('F5')
        self.assertEqual(course.plan(x)['status'], 'NO_COMMON_PAIR_IN_MENU')

    def test_restored_localized_rows_and_key_replay(self):
        p = C / 'revision-workshop'
        for family, prefix, times, key in [('F4','M',(12,18),((6,False),(8,False))),('F5','K',(10,20),((3,False),(9,False))),('F6','Q',(10,15),((9,False),(6,True)))]:
            en = extracted_rows(p/(family+'-en.md'))
            ar = extracted_rows(p/(family+'-ar.md'))
            self.assertTrue(en)
            self.assertEqual(en, ar)
            rr = [evaluate(en,t,[prefix+str(i) for i in range(1,5)]) for t in times]
            self.assertEqual(tuple(r[:2] for r in rr), key)
        self.assertEqual(rr[1][2]['Q1'], ('OUTSIDE',None))
        self.assertEqual(rr[1][2]['Q3'], ('ACTIVE',0))

    def test_delay_and_locale_change_do_not_manufacture_transfer(self):
        def item(i,f):
            return dict(id=i, revision='r2', family=f,target='T',rubric_revision='R',criteria=['explain'],allowed_supports=['calculator'])
        def attempt(i,t,phase,revision='r2'):
            return dict(kind='attempt', time=t,item=i,revision=revision,rubric_revision='R',phase=phase,response_ref='synthetic:'+i,supports=['calculator'],results={'explain':'PASS'})
        d=dict(scope='synthetic',history_complete=True,min_delay=10080,items=[item('F4-en','F4'),item('F4-ar','F4'),item('F5-ar','F5'),item('F6-en','F6')],events=[dict(kind='instruction',time=0,families=['practice'],target='T',evidence_ref='synthetic:lesson'),attempt('F4-en',60,'immediate'),attempt('F4-ar',61,'delayed'),attempt('F5-ar',100,'delayed'),attempt('F6-en',10140,'delayed')])
        self.assertEqual([r['status'] for r in evidence.review(d)['attempts']], ['INDEPENDENT_IN_LEDGER','EXPOSED_FAMILY','DELAY_NOT_ESTABLISHED','DELAYED_IN_LEDGER'])
        d['events'][-1]['revision']='r1'
        self.assertEqual(evidence.review(d)['attempts'][-1]['status'],'STALE_ITEM_OR_RUBRIC')

    def test_term_tokens_are_not_semantic_equivalence(self):
        d = read(L/'educational-termbank.json')
        r = locale.run(d)
        self.assertEqual(r['status'], 'TOKEN_AND_TERMBANK_CONTRACT_PASSED')
        self.assertTrue(all(s['semantic_review']=='REQUIRED_NOT_AUTOMATIC' for s in r['segments']))
        bad=d['segments'][1];bad['translations']['en']='An {term:unknown} is a {term:zero}.'
        self.assertEqual(locale.run(d)['status'],'TOKEN_AND_TERMBANK_CONTRACT_PASSED')
        self.assertNotEqual(bad['translations']['en'],bad['source'])
        bad['translations']['en']='An {term:unknown} is zero.'
        with self.assertRaises(ValueError): locale.run(d)

    def test_visual_unknown_linkage_bounds_and_visible_qualifier(self):
        for n in range(1,7):
            for b in range(n+1):
                for a in range(n+1):
                    model=visual.admit(dict(total=n,before_positive=b,after_positive=a))
                    before=set(range(b))
                    changes=[len(before^set(x)) for x in combinations(range(n),a)]
                    self.assertEqual((model['minimum'],model['maximum']),(min(changes),max(changes)))
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);visual.export(dict(total=10,before_positive=4,after_positive=6),p)
            for name in ('paired-slots.svg','transition-matrices.svg'):
                root=ET.parse(p/name).getroot()
                text=' '.join(t.text or '' for t in root.iter() if t.tag.endswith(('text','desc')))
                self.assertIn('2 of 10 changed' if name=='paired-slots.svg' else 'Off-diagonal sum = 2',text)
                self.assertIn('not observed individual transitions',text)
            self.assertIn('not observed individual transitions',(p/'text-equivalent.md').read_text())

    def test_writing_anchor_check_is_not_polarity_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            a,b=Path(tmp)/'a.txt',Path(tmp)/'b.txt'
            a.write_text('In a synthetic test, 2 of 10 changed. No observed individual linkage.\n')
            b.write_text('In a synthetic test, 2 of 10 did not change. Observed individual linkage.\n')
            x=subprocess.run([sys.executable,'-B',str(W/'scripts/anchor_check.py'),str(a),str(b)],capture_output=True,text=True)
            self.assertEqual(x.returncode,0)
            self.assertIn('semantic fidelity still requires',x.stdout)
            self.assertNotEqual(a.read_text(),b.read_text())
        self.assertIn('Learn from a specific author correction',(W/'references/author-agency-and-coaching.md').read_text())
        self.assertIn('96 of 420 forbidden requests accepted',(W/'references/meaning-critical-handoff-w4g.md').read_text())
        self.assertIn('scientific manuscript integrity',(W/'SKILL.md').read_text())


if __name__ == '__main__': unittest.main()
