import copy,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from proof_trace_intake import normalize,digest

def node(name,kind='theorem',t=None,b=None,availability='available'):
    return {'declaration_id':name,'kind':kind,'origin':'Fixture.lean','statement_sha256':None,'direct_type_refs':[] if t is None else t,'direct_body_refs':([] if b is None else b) if availability=='available' else None,'body_availability':availability}
def sample():
    return {'source':{'repository':'fixture:proof','revision':'fixture1','source_sha256':'a'*64,'toolchain':'none','library_revision':'not_applicable','environment_sha256':None,'exporter_revision':'fixture1','evidence_class':'declared_fixture'},'roots':['Demo.goal'],'declarations':[node('Demo.goal',t=['Demo.Type'],b=['Demo.implicit']),node('Demo.Type','definition',b=['Demo.ax']),node('Demo.implicit',b=['Demo.ax']),node('Demo.ax','axiom',availability='not_applicable')], 'axiom_report':None}
def run(d,sp=None,tp=None):return normalize(d,sp or digest(d['source']),tp or digest(d))
class ProofTraceTests(unittest.TestCase):
    def test_two_edge_kinds(self):
        r=run(sample());self.assertEqual(r['roots']['Demo.goal']['reachable_axioms'],['Demo.ax']);self.assertEqual(r['roots']['Demo.goal']['coverage'],'DECLARED_CLOSED');self.assertEqual(len(r['edges']),4)
    def test_missing(self):
        d=sample();d['declarations'].pop(2);r=run(d);self.assertIn('Demo.implicit',r['roots']['Demo.goal']['missing_declarations'])
    def test_opaque(self):
        d=sample();d['declarations'][2]['body_availability']='hidden';d['declarations'][2]['direct_body_refs']=None;self.assertEqual(run(d)['roots']['Demo.goal']['unknown_bodies'],['Demo.implicit'])
    def test_empty_distinct(self):
        d=sample();d['declarations'][2]['direct_body_refs']=[];r=run(d);self.assertEqual(r['roots']['Demo.goal']['unknown_bodies'],[])
    def test_unknown_type(self):
        d=sample();d['declarations'][1]['direct_type_refs']=None;self.assertEqual(run(d)['roots']['Demo.goal']['unknown_types'],['Demo.Type'])
    def test_cycle_retained(self):
        d=sample();d['declarations'][1]['direct_body_refs']=['Demo.implicit'];d['declarations'][2]['direct_body_refs']=['Demo.Type'];self.assertIn(['Demo.Type','Demo.implicit'],run(d)['cyclic_components'])
    def test_self_loop(self):
        d=sample();d['declarations'][2]['direct_body_refs']=['Demo.implicit'];self.assertIn(['Demo.implicit'],run(d)['cyclic_components'])
    def test_unknown_unreachable_not_poison(self):
        d=sample();d['declarations'].append(node('Unused',b=['Missing']));self.assertEqual(run(d)['roots']['Demo.goal']['coverage'],'DECLARED_CLOSED')
    def test_duplicate(self):
        d=sample();d['declarations'].append(copy.deepcopy(d['declarations'][0]));self.assertRaises(ValueError,run,d)
    def test_duplicate_edge(self):
        d=sample();d['declarations'][0]['direct_body_refs']=['Demo.implicit']*2;self.assertRaises(ValueError,run,d)
    def test_bad_hidden(self):
        d=sample();d['declarations'][2]['body_availability']='hidden';self.assertRaises(ValueError,run,d)
    def test_available_requires_list(self):
        d=sample();d['declarations'][2]['direct_body_refs']=None;self.assertRaises(ValueError,run,d)
    def test_axiom_body(self):
        d=sample();d['declarations'][3]['body_availability']='available';d['declarations'][3]['direct_body_refs']=[];self.assertRaises(ValueError,run,d)
    def test_source_rebind(self):
        d=sample();p=digest(d['source']);d['source']['revision']='other';self.assertRaises(ValueError,run,d,p)
    def test_trace_rebind(self):
        d=sample();p=digest(d);d['declarations'][0]['direct_body_refs']=[];self.assertRaises(ValueError,run,d,None,p)
    def test_axiom_report_disagreement(self):
        d=sample();d['axiom_report']={'Demo.goal':[]};self.assertEqual(run(d)['roots']['Demo.goal']['axiom_comparison'],'CONFLICT')
    def test_textual_never_promoted(self):
        d=sample();d['source']['evidence_class']='textual_candidates';self.assertEqual(run(d)['roots']['Demo.goal']['coverage'],'TEXTUAL_ONLY')
    def test_export_requires_environment(self):
        d=sample();d['source']['evidence_class']='exported_trace';self.assertRaises(ValueError,run,d)
    def test_invalid_statement_identity(self):
        d=sample();d['declarations'][0]['statement_sha256']='broken';self.assertRaises(ValueError,run,d)
    def test_export_requires_library_identity(self):
        d=sample();d['source'].update({'evidence_class':'exported_trace','toolchain':'Lean4-declared','environment_sha256':'b'*64});self.assertRaises(ValueError,run,d)
    def test_no_kernel_claim(self): self.assertEqual(run(sample())['kernel_validation'],'NOT_ESTABLISHED')
