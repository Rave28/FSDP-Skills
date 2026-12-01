import unittest,json,sys,itertools
from pathlib import Path
from fractions import Fraction as F
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'scripts'))
from practice_trial import solve,rate

def load(n='review-candidate'):return json.loads((R/'examples'/f'{n}.json').read_text())
class TestPracticeTrial(unittest.TestCase):
    def test_inconclusive(self):
        r=solve(load('inconclusive-practice'));self.assertEqual(r['status'],'HOLD_INCONCLUSIVE_COHORT');self.assertEqual(r['target_success']['range'],[F(7,10),F(4,5)])
    def test_model_not_field(self):self.assertEqual(solve(load('model-not-field'))['status'],'HOLD_LOCAL_PREMISES')
    def test_guard_precedence(self):
        d=load();d['opportunity_records'][0]['protected_guard_preserved']=False;d['declared_trial_approval']=False;self.assertEqual(solve(d)['status'],'RECOMMEND_PAUSE_AND_REPAIR_GUARD')
    def test_training_same_family(self):
        d=load();d['training_records'][0]['assessment_family']='practice_A';self.assertEqual(solve(d)['status'],'HOLD_INDEPENDENT_TRANSFER')
    def test_stale_and_missing(self):
        d=load();d['opportunity_records'][0]['revision']='old';d['opportunity_records'].pop();r=solve(d);self.assertEqual(r['protected_guard']['unknown'],2);self.assertEqual(r['status'],'HOLD_INCONCLUSIVE_COHORT')
    def test_review_not_authority(self):
        r=solve(load());self.assertEqual(r['status'],'ELIGIBLE_FOR_SCOPED_HUMAN_REVIEW');self.assertEqual(r['context'],'synthetic');d=load();d['declared_trial_approval']=False;self.assertEqual(solve(d)['status'],'NO_DECLARED_TRIAL_APPROVAL')
    def test_completion_bounds(self):
        for n in range(1,6):
            for values in itertools.product([True,False,None],repeat=n):
                possible=[F(sum((v if v is not None else k) is True for v,k in zip(values,completion)),n) for completion in itertools.product([False,True],repeat=n)]
                self.assertEqual(rate(values)['range'],[min(possible),max(possible)])
if __name__=='__main__':unittest.main()
