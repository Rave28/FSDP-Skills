import sys,unittest,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from finite_regions import project,producer_probability
S={'population_id':'finite-P','intervention_id':'T','comparator_id':'C','outcome_id':'Y','horizon_id':'H'}
G=[{'id':'A','units':['a1','a2']},{'id':'B','units':['b1','b2']}]
def region(id,groups,rows,risk='1/20',kind='DESIGN_CONFIDENCE'):
    return {'source_id':id,'source_sha256':('a' if id=='x' else 'b')*64,'basis':'synthetic admitted premise','scope':S,'strata':groups,'total_vectors':rows,'kind':kind,'risk':risk}
def model(regions):return {'scope':S,'strata':G,'target_coefficients':['1/4','1/4'],'regions':regions}
class Regions(unittest.TestCase):
    def test_joint_not_marginal(self):
        r=project(model([region('x',G,[[2,0],[0,2]])]));self.assertEqual(r['target_values'],['1/2']);self.assertEqual(r['coverage_lower'],'19/20');self.assertEqual(r['compatible_total_vectors'],[[0,2],[2,0]])
    def test_projection_subset_and_shared_dependence(self):
        r=project(model([region('x',G,[[2,0],[0,2],[-1,-1]]),region('y',[G[0]],[[0]],'1/10')]));self.assertEqual(r['compatible_total_vectors'],[[0,2]]);self.assertEqual(r['coverage_lower'],'17/20');self.assertEqual(r['target_values'],['1/2'])
    def test_disconnected_target(self):
        r=project(model([region('x',G,[[-2,-2],[2,2]],'0','HARD_CONDITIONAL')]));self.assertEqual(r['target_values'],['-1','1']);self.assertEqual(r['status'],'EXACT_CONDITIONAL_SUPPORT')
    def test_conflict_is_not_model_inconsistency(self):
        m=model([region('x',G,[[0,0]]),region('y',[G[0]],[[1]],'0','HARD_CONDITIONAL')]);self.assertEqual(project(m)['status'],'EMPTY_CONFIDENCE_SET');m['regions'][0]['kind']='HARD_CONDITIONAL';m['regions'][0]['risk']='0';self.assertEqual(project(m)['status'],'INCONSISTENT_HARD_MODEL')
    def test_scope_and_membership_rejected(self):
        m=model([region('x',G,[[0,0]])]);m=copy.deepcopy(m);m['regions'][0]['scope']=dict(S,horizon_id='changed')
        with self.assertRaises(ValueError):project(m)
        m=model([region('x',[{'id':'A','units':['b1','a2']}],[[0]])]);
        with self.assertRaises(ValueError):project(m)
    def test_invalid_rows_risks(self):
        for r in [region('x',G,[[3,0]]),region('x',G,[[True,0]]),region('x',G,[[0,0]],'1/20','HARD_CONDITIONAL'),region('x',G,[[0,0]],'0')]:
            with self.assertRaises(ValueError):project(model([r]))
    def test_exact_large_producer_denominator(self):
        from fractions import Fraction as F
        self.assertEqual(producer_probability('1/100000000000000000003'),F(1,100000000000000000003))
        with self.assertRaises(ValueError):producer_probability('2')
    def test_no_independence_bonus(self):
        r=project(model([region('x',[G[0]],[[0]],'3/5'),region('y',[G[1]],[[0]],'3/5')]));self.assertEqual(r['coverage_lower'],'0')
if __name__=='__main__':unittest.main()
