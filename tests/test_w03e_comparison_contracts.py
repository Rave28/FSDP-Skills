"""Public synthetic contract contrasts. No model calls or historical study replay."""
import importlib.util
import unittest
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / 'skills' if (ROOT / 'skills').is_dir() else ROOT / 'selected'


def load_script(owner, filename, name):
    spec = importlib.util.spec_from_file_location(name, SKILLS / owner / 'scripts' / filename)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class ComparisonContracts(unittest.TestCase):
    def test_valid_result_does_not_require_method_trial(self):
        # A finite arithmetic witness is independently checkable, while the
        # proposed comparative model outcome is entirely unobserved.
        self.assertEqual(Fraction(1, 2) + Fraction(1, 3), Fraction(5, 6))
        mod = load_script('fsdp-skill-evaluation','regrade_local_pairs.py','w03e_regrade')
        contract = {'schema_version':1,'regime':'LOCAL_DEVELOPMENT',
                    'arms':{'direct':'a'*64,'candidate':'b'*64},
                    'cases':[{'id':'synthetic','family':'public','input_sha256':'1'*64,
                              'opportunity':'matched','grade':'EXACT_JSON',
                              'expected':'5/6','protected':False}]}
        out=mod.assess(contract, [], mod.digest(contract))
        self.assertEqual(out['status'],'INCOMPLETE_OR_INVALID')
        self.assertEqual(out['complete_pairs'],0)
        self.assertFalse(out['causal_claim'])
        self.assertFalse(out['native_admission'])
        self.assertEqual(out['planned_contrast_bounds']['lower_sum'],-1)
        self.assertEqual(out['planned_contrast_bounds']['upper_sum'],1)

    def test_selection_shift_is_not_fixed_task_solving(self):
        # Identical solver policy, but different selected tasks.
        solved={'easy':1,'hard':0}
        self.assertEqual(solved['easy']-solved['hard'],1)
        self.assertEqual(sum(solved[k]-solved[k] for k in solved),0)

    def test_frame_shift_can_change_score_without_changing_output(self):
        # Defined contextual rank-based evaluator, not a real judge trace.
        a=('A',80); b=('B',70); c=('C',90)
        score=lambda x,pool: Fraction(sum(y[1]<x[1] for y in pool),len(pool)-1)
        self.assertEqual(score(a,[a,b]),1)
        self.assertEqual(score(a,[a,b,c]),Fraction(1,2))
        self.assertEqual(a,('A',80))

    def test_bundle_win_does_not_identify_component_synergy(self):
        # Same observed base and combined outcome, different unobserved
        # component outcomes. Inclusion-exclusion interaction changes sign.
        base,bundle=0,1
        interaction=lambda a,b:bundle-a-b+base
        self.assertEqual(interaction(0,0),1)
        self.assertEqual(interaction(1,1),-1)

    def test_historical_materiality_threshold_is_not_scientific_validity(self):
        mod=load_script('dry-lab-breakthrough-and-cfo-auditor','compare_metrics.py','w03e_compare')
        # Exact feasible construction improves a declared objective by 1%.
        incumbent=sum([50,50]); candidate=sum([49,50]);
        self.assertEqual(Fraction(incumbent-candidate,incumbent),Fraction(1,100))
        self.assertLess(candidate,incumbent)
        self.assertFalse(mod.compare(incumbent,candidate,'minimize')['arithmetic_threshold_passed'])
        # The arithmetic investment threshold and scientific comparison are
        # separate properties. No claim of customer value or actual deployment.

if __name__=='__main__':unittest.main()
