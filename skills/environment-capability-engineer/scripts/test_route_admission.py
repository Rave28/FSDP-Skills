import copy,unittest
from route_admission import assess,basis,digest

def fixture():
    q={'task':'minimum opening cash','input_sha256':'1'*64,'target':{'property':'minimum','unit':'CU'},'host':'current-local-attempt','allowed_effects':['local_compute'],'routes':[]}
    for k,m in [('direct','DIRECT'),('package','LOCAL_TOOL'),('native','NATIVE_READ')]:
        q['routes'].append({'id':k,'mode':m,'operation':k+'-operation','effect':'local_compute' if m!='NATIVE_READ' else 'read_only','target_sha256':digest(q['target'])})
    o=[]
    for r in q['routes']:
        gates={'authority':'SCOPE_REVIEW','semantics':'DOMAIN_REVIEW'}
        if r['mode']=='LOCAL_TOOL':gates.update(resource='EXACT_RESOURCE_REVIEW',runtime='RUNTIME_OBSERVATION')
        if r['mode']=='NATIVE_READ':gates.update(schema='SCHEMA_DISCOVERY',access='ACCESS_OBSERVATION')
        for g,k in gates.items():o.append({'route':r['id'],'gate':g,'basis_sha256':basis(q,r),'kind':k,'state':'PASS','ref':g+'-evidence'})
    return q,o
class Tests(unittest.TestCase):
    def run_case(self,q,o):return assess(q,o,digest(q))
    def test_direct_and_local(self):
        q,o=fixture();r=self.run_case(q,o);self.assertEqual(r['eligible'],['direct','package']);self.assertEqual(r['probe_candidates'],[]);self.assertEqual(r['execution'],'NOT_RUN')
    def test_schema_not_permission(self):
        q,o=fixture();q['allowed_effects']+=['read_only'];o=[x for x in o if x['gate']!='authority'];r=self.run_case(q,o);self.assertEqual(r['eligible'],[])
    def test_stale_input(self):
        q,o=fixture();q['input_sha256']='2'*64;self.assertFalse(self.run_case(q,o)['eligible'])
    def test_stale_host(self):
        q,o=fixture();q['host']='later';self.assertFalse(self.run_case(q,o)['eligible'])
    def test_missing_runtime_not_ready(self):
        q,o=fixture();o=[x for x in o if x['gate']!='runtime'];self.assertEqual(self.run_case(q,o)['eligible'],['direct'])
    def test_missing_resource(self):
        q,o=fixture();o=[x for x in o if x['gate']!='resource'];self.assertEqual(self.run_case(q,o)['eligible'],['direct'])
    def test_denial_blocks(self):
        q,o=fixture();next(x for x in o if x['route']=='package' and x['gate']=='authority')['state']='FAIL';r=self.run_case(q,o);self.assertEqual(r['eligible'],['direct']);self.assertEqual(r['routes']['package']['status'],'BLOCKED')
    def test_wrong_target(self):
        q,o=fixture();q['routes'][0]['target_sha256']='3'*64;self.assertNotIn('direct',self.run_case(q,o)['eligible'])
    def test_wrong_evidence_kind(self):
        q,o=fixture();next(x for x in o if x['gate']=='runtime')['kind']='SCHEMA_DISCOVERY';self.assertNotIn('package',self.run_case(q,o)['eligible'])
    def test_unresolved_when_no_route(self):
        q,o=fixture();o=[x for x in o if x['route']=='package' and x['gate']=='authority'];r=self.run_case(q,o);self.assertFalse(r['eligible']);self.assertIn('package:runtime',r['probe_candidates']);self.assertEqual(r['authority'],'NOT_GRANTED')
    def test_blocked_route_not_probe(self):
        q,o=fixture();o=[x for x in o if x['gate']=='authority'];next(x for x in o if x['route']=='package')['state']='FAIL';self.assertNotIn('package:runtime',self.run_case(q,o)['probe_candidates'])
    def test_duplicates_rejected(self):
        q,o=fixture();self.assertRaises(ValueError,self.run_case,q,o+[o[0]])
    def test_independent_pin(self):
        q,o=fixture();self.assertRaises(ValueError,assess,q,o,'0'*64)
    def test_external_effect_unsupported(self):
        q,o=fixture();q['allowed_effects']+=['external_write'];q['routes'][0]['effect']='external_write';self.assertRaises(ValueError,self.run_case,q,o)
    def test_changed_route_isolated(self):
        q,o=fixture();q['routes'][1]['operation']='different';self.assertEqual(self.run_case(q,o)['eligible'],['direct'])
if __name__=='__main__':unittest.main()
