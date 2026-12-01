import copy, sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from proof_roles import analyze

def node(i,p,depends=(),assumptions=(),unit='U',access='reported',role='bound'):
    return {'id':i,'role':role,'provides':[p],'depends':[{'node':n,'property':q} for n,q in depends], 'assumptions':list(assumptions), 'source':{'id':'source-'+i,'revision':'r1','locator':'section 1','evidence_unit':unit,'access':access}}
def fixture():
    return {'nodes':[node('P','p',assumptions=['base']),node('A','bound',[('P','p')]),node('T','target',[('A','bound')]),node('B','bound',assumptions=['base'],unit='V'),node('C','bound',assumptions=['extra']),node('D','bound',[('T','target')]),node('E','different',role='bound'),node('F','bound',access='unknown',unit=None)],'target':'T','replace':'A','admitted_assumptions':['base']}
def status(out,i):return next(x['status'] for x in out['alternatives'] if x['id']==i)
class ProofRoles(unittest.TestCase):
    def test_required_closure(self): self.assertEqual(analyze(fixture())['required_nodes'],['A','P','T'])
    def test_candidate(self): self.assertEqual(status(analyze(fixture()),'B'),'BRIDGE_REVIEW_REQUIRED')
    def test_missing_assumption(self): self.assertEqual(status(analyze(fixture()),'C'),'MISSING_ASSUMPTIONS')
    def test_circular(self): self.assertEqual(status(analyze(fixture()),'D'),'CIRCULAR_REPLACEMENT')
    def test_role_not_property(self): self.assertEqual(status(analyze(fixture()),'E'),'PROPERTY_MISMATCH')
    def test_unknown_evidence(self): self.assertEqual(status(analyze(fixture()),'F'),'SOURCE_UNRESOLVED')
    def test_overlap(self): self.assertEqual(analyze(fixture())['shared_evidence_units'],{'U':['A','P','T']})
    def test_dependency_assumption(self):
        x=fixture();x['nodes'][3]['depends']=[{'node':'C','property':'bound'}]; self.assertEqual(status(analyze(x),'B'),'MISSING_ASSUMPTIONS')
    def test_multi_consumer_property(self):
        x=fixture();x['nodes'][1]['provides'].append('second');x['nodes'][2]['depends'].append({'node':'A','property':'second'});self.assertEqual(status(analyze(x),'B'),'PROPERTY_MISMATCH')
    def test_target_replacement(self):
        x=fixture();x['replace']='T';self.assertEqual(analyze(x)['needed_properties'],['target'])
    def test_unused(self):
        x=fixture();x['replace']='B';self.assertRaises(ValueError,analyze,x)
    def test_missing_dependency(self):
        x=fixture();x['nodes'][1]['depends'][0]['node']='missing';self.assertRaises(ValueError,analyze,x)
    def test_wrong_dependency_property(self):
        x=fixture();x['nodes'][1]['depends'][0]['property']='bad';self.assertRaises(ValueError,analyze,x)
    def test_duplicate_node(self):
        x=fixture();x['nodes'].append(copy.deepcopy(x['nodes'][0]));self.assertRaises(ValueError,analyze,x)
    def test_cycle(self):
        x=fixture();x['nodes'][0]['depends']=[{'node':'T','property':'target'}];self.assertRaises(ValueError,analyze,x)
    def test_missing_source_locator(self):
        x=fixture();del x['nodes'][0]['source']['locator'];self.assertRaises(ValueError,analyze,x)
    def test_no_admission_of_hypothesis(self):
        x=fixture();x['nodes'][3]['source']['access']='hypothesis';self.assertEqual(status(analyze(x),'B'),'SOURCE_UNRESOLVED')
    def test_repeated_unit_not_independent(self):
        x=fixture();x['nodes'][3]['source']['evidence_unit']='U';self.assertEqual(next(t for t in analyze(x)['alternatives'] if t['id']=='B')['overlap_with_target_units'],['U'])
    def test_target_missing_assumption(self):
        x=fixture();x['admitted_assumptions']=[];self.assertEqual(analyze(x)['missing_target_assumptions'],['base'])
    def test_bool_not_string(self):
        x=fixture();x['nodes'][0]['provides']=[True];self.assertRaises(ValueError,analyze,x)
if __name__=='__main__':unittest.main()
