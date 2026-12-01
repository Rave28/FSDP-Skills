"""Public synthetic regressions, not model trials or a protected benchmark."""
import itertools
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from regrade_local_pairs import assess, digest


def fixture(pairs, protected=(0,)):
    contract = {'schema_version': 1, 'regime': 'LOCAL_DEVELOPMENT',
                'arms': {'direct': 'a'*64, 'candidate': 'b'*64},
                'cases': [{'id': str(i), 'family': 'public-synthetic',
                           'input_sha256': digest(['public', i]), 'opportunity': 'matched',
                           'grade': 'EXACT_JSON', 'expected': True, 'protected': i in protected}
                          for i in range(len(pairs))]}
    rows = []
    for i, pair in enumerate(pairs):
        for arm, score in zip(('direct', 'candidate'), pair):
            if score is None:
                continue
            row = {'case': str(i), 'arm': arm, 'input_sha256': contract['cases'][i]['input_sha256'],
                   'revision': contract['arms'][arm], 'opportunity': 'matched', 'regime': 'LOCAL_DEVELOPMENT',
                   'output': bool(score), 'declared_grade': score}
            row['receipt_sha256'] = digest(row)
            rows.append(row)
    return contract, rows


class PlannedBounds(unittest.TestCase):
    def evaluate(self, pairs):
        c, r = fixture(pairs)
        return assess(c, r, digest(c))

    def test_complete_positive_collapses(self):
        out = self.evaluate([(0,1),(1,1)])
        self.assertEqual(out['planned_contrast_bounds'], {'lower_sum':1,'upper_sum':1,'denominator':2,'unknown_direct':0,'unknown_candidate':0,'unresolved_protected_losses':[]})
        self.assertFalse(out['causal_claim'])

    def test_partial_pair_uses_available_side(self):
        b = self.evaluate([(1,None),(None,1)])['planned_contrast_bounds']
        self.assertEqual((b['lower_sum'],b['upper_sum'],b['denominator']),(-1,1,2))
        self.assertEqual(b['unresolved_protected_losses'],['0'])

    def test_complete_case_win_does_not_fix_full_direction(self):
        out = self.evaluate([(0,1),(1,None),(None,None)])
        self.assertEqual(out['status'],'INCOMPLETE_OR_INVALID')
        self.assertEqual(out['wins'],['0'])
        b=out['planned_contrast_bounds']
        self.assertEqual((b['lower_sum'],b['upper_sum']),(-1,2))

    def test_invalid_grade_becomes_unknown_not_a_confirmed_loss(self):
        c,r=fixture([(1,1)])
        r[1]['output']=False
        r[1]['receipt_sha256']=digest({k:v for k,v in r[1].items() if k!='receipt_sha256'})
        out=assess(c,r,digest(c)); b=out['planned_contrast_bounds']
        self.assertEqual(out['issues'][0]['status'],'INVALID_GRADE')
        self.assertEqual(out['protected_regressions'],[])
        self.assertEqual((b['lower_sum'],b['upper_sum']),(-1,0))
        self.assertEqual(b['unresolved_protected_losses'],['0'])

    def test_protected_uncertainty_not_invented_when_loss_impossible(self):
        for pair in [(0,None),(None,1)]:
            self.assertEqual(self.evaluate([pair])['planned_contrast_bounds']['unresolved_protected_losses'],[])

    def test_observed_protected_loss_is_separate(self):
        out=self.evaluate([(1,0),(0,None)])
        self.assertEqual(out['status'],'PROTECTED_REGRESSION')
        self.assertEqual(out['protected_regressions'],['0'])
        self.assertEqual(out['planned_contrast_bounds']['unresolved_protected_losses'],[])

    def test_all_unknown(self):
        b=self.evaluate([(None,None),(None,None)])['planned_contrast_bounds']
        self.assertEqual((b['lower_sum'],b['upper_sum'],b['denominator']),(-2,2,2))

    def test_sharp_for_all_81_two_pair_patterns(self):
        checked=0
        for flat in itertools.product((None,0,1), repeat=4):
            pairs=list(zip(flat[::2],flat[1::2])); b=self.evaluate(pairs)['planned_contrast_bounds']
            sums=[a[1]-a[0]+a[3]-a[2] for a in itertools.product(*[(0,1) if s is None else (s,) for s in flat])]
            self.assertEqual((b['lower_sum'],b['upper_sum']),(min(sums),max(sums)))
            checked+=1
        self.assertEqual(checked,81)

if __name__=='__main__': unittest.main()
